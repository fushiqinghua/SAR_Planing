"""H4 transport for the same official ESPC-D-V02 ice archive and native box."""
from asar_repro.h2_forcing import DataIneligible
from h2_hycom import acquire_hycom as acquire_ncss, requests_for
from h3_hycom_dap import (
    CF_EPOCH, DAS, TIME_AXIS, attributes, acquire_hycom_dap,
    dap_url, packed_product, time_axis, unpack,
)


def acquire_current(root, raw, block, attempts, access):
    if access == "ncss":
        return acquire_ncss(root, raw, block, attempts)
    if access != "dap":
        raise ValueError("H4 current transport must use official DAP2 or NCSS")
    try:
        return acquire_hycom_dap(root, raw, block, attempts)
    except ValueError as error:
        if str(error) != "HYCOM DAP requests require consecutive native hours":
            raise
        axis_path = raw / "ESPC-D-V02_ice_2025.time.txt"
        axis = time_axis(axis_path.read_bytes())
        try:
            for request in requests_for(block):
                dap_url(request["valid_times_utc"], axis)
        except ValueError as missing:
            raise DataIneligible("Official HYCOM native time axis omits a registered frame") from missing
        raise
