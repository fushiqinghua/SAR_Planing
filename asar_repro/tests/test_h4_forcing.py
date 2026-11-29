"""H4-specific raw-scope, qualification and UTC regressions."""
from hashlib import sha256
from types import SimpleNamespace

import numpy as np
import pytest

import h4_protocol
import prepare_eight_neighbor_h4 as prepare
from asar_repro import h4_forcing as forcing
from h4_acquire import wind_requests


@pytest.fixture
def blocks():
    return h4_protocol.read(h4_protocol.REGISTRY)["blocks"]


def test_h4_only_new_raw_date_scope(tmp_path, blocks):
    block = blocks[0]
    data = b"already captured fixture bytes"
    sha = sha256(data).hexdigest()
    for prefix in ("h3/lake_h3_d1", f"h4/{blocks[1]['id']}", f"h4/{block['id']}"):
        path = tmp_path / "data/raw" / prefix / "source.nc"
        path.parent.mkdir(parents=True)
        path.write_bytes(data)
        name = path.relative_to(tmp_path)
        if prefix == f"h4/{block['id']}":
            assert forcing.verify_file(tmp_path, block, name, sha) == path
            with pytest.raises(ValueError, match="SHA-256"):
                forcing.verify_file(tmp_path, block, name, "0" * 64)
        else:
            with pytest.raises(ValueError, match="outside"):
                forcing.verify_file(tmp_path, block, name, sha)


def test_h4_source_requests_are_the_registered_products(blocks):
    lake, hudson = blocks[0], blocks[3]
    hrrr = wind_requests(lake)
    assert [(product, cycle.hour, lead) for product, _, cycle, lead in hrrr] == [
        ("HRRR", hour, 0) for hour in range(13, 18)
    ]
    assert all("/hrrr.20250729/conus/" in url for _, url, _, _ in hrrr)
    gfs = wind_requests(hudson)
    assert [(product, cycle.hour, lead) for product, _, cycle, lead in gfs] == [
        ("GFS", 18, lead) for lead in range(3, 34, 3)
    ]
    assert all("/gfs.20250821/18/atmos/" in url for _, url, _, _ in gfs)


def test_h4_fallback_only_after_documented_ineligibility(blocks):
    records = [dict(block_id=b["id"], status="eligible", J=0, Pd=100) for b in blocks[:6]]
    records[0]["status"] = "blocked"
    second = dict(block_id=blocks[7]["id"], status="eligible")
    assert h4_protocol.choose_dates(blocks, records + [second])[2] == [blocks[0]["id"]]
    records[0]["status"] = "ineligible"
    assert h4_protocol.choose_dates(blocks, records + [second])[2] == [blocks[6]["id"]]
    first = dict(block_id=blocks[6]["id"], status="ineligible")
    chosen, substitutions, waiting, exhausted = h4_protocol.choose_dates(blocks, records + [first, second])
    assert chosen[0] == blocks[7] and substitutions == {blocks[7]["id"]: blocks[0]["id"]}
    assert not waiting and not exhausted


def test_reader_rejects_wrong_source_identity_and_lost_probe(tmp_path, blocks, monkeypatch):
    block = blocks[0]
    native = forcing.expected_clock(block)[0]
    sources = [{"local_path": "fixture", "sha256": "a" * 64}]
    manifest = dict(block_id=block["id"], date=block["date"], scene=block["scene"],
                    wind=sources, current=sources, source_kind="historical_reconstruction_not_online_forecast")
    field = dict(times=native, metadata={}, values=np.zeros((5, 2, 2, 2)), sources=sources)
    wind = SimpleNamespace(role="wind", **field)
    current = SimpleNamespace(role="current", **field)
    wind.probe = current.probe = lambda *_: (np.zeros((2, 2)), np.array(["ok", "ok"]))
    for name, impl in (("_wind_inventory", lambda *_: None), ("_lake_inventory", lambda *_: None),
                       ("_wind", lambda *_: wind), ("_current", lambda *_: current)):
        monkeypatch.setattr(forcing, name, impl)
    _, validation = forcing.load_h4_forcing(tmp_path, block, manifest)
    assert validation["native_window_utc"] == ["2025-07-29T14:45:00Z", "2025-07-29T15:53:00Z"]
    with pytest.raises(ValueError, match="different date"):
        forcing.load_h4_forcing(tmp_path, block, dict(manifest, date=blocks[1]["date"]))
    current.probe = lambda *_: (np.zeros((2, 2)), np.array(["ok", "land"]))
    with pytest.raises(forcing.DataIneligible, match="unavailable at LKP/CSP"):
        forcing.load_h4_forcing(tmp_path, block, manifest)


def test_transport_error_remains_unresolved_in_audit(tmp_path, monkeypatch, blocks):
    monkeypatch.setattr(prepare, "capture_for", lambda *_: (
        dict(status="blocked", reason="network", error="transport unavailable"), {},
    ))
    result = prepare.audit_block(tmp_path, blocks[3], "fixture")
    assert result["status"] == "blocked"
    assert result["reason"] == "network"
