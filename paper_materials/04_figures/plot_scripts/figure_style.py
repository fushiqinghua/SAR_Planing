"""Shared, restrained thesis illustration style. No fonts are bundled."""
from __future__ import annotations
import matplotlib as mpl
from matplotlib import font_manager

PALETTE = {
    "ink": "#253440", "muted": "#647482", "grid": "#D4DFE5",
    "asar": "#606B77", "pt": "#9AA3AC", "aco": "#8066A2",
    "c0_4": "#52758C", "c0_8": "#28649C", "gated": "#C75B39",
    "lazy": "#746F9C", "drift_mid": "#62A3A8", "drift_end": "#237D88",
    "drift_initial": "#84939E", "special": "#7C858C",
}

CJK = ("SimSun", "Songti SC", "Noto Serif CJK SC", "Source Han Serif SC",
       "Microsoft YaHei", "Noto Sans CJK SC", "Source Han Sans SC", "SimHei")
LATIN = ("Times New Roman", "Liberation Serif", "STIXGeneral", "DejaVu Serif")


def configure(language="zh", font=None):
    available = {f.name for f in font_manager.fontManager.ttflist}
    candidates = (font,) if font else (CJK if language == "zh" else LATIN)
    selected = next((x for x in candidates if x in available), None)
    if not selected:
        raise RuntimeError("No suitable installed font. Specify --font with an installed family, "
                           "or use --lang en. Do not export missing-glyph squares.")
    # Prefer an installed CJK family for the entire bilingual figure to prevent
    # inconsistent fallback across Matplotlib versions.
    mpl.rcParams.update({
        "font.family": [selected], "font.size": 8.5, "axes.titlesize": 10,
        "axes.titleweight": "semibold", "axes.labelsize": 8.5,
        "xtick.labelsize": 7.8, "ytick.labelsize": 7.8, "legend.fontsize": 7.3,
        "axes.linewidth": .65, "axes.edgecolor": PALETTE["muted"],
        "axes.labelcolor": PALETTE["ink"], "text.color": PALETTE["ink"],
        "xtick.color": PALETTE["muted"], "ytick.color": PALETTE["muted"],
        "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "figure.facecolor": "white", "axes.facecolor": "white",
        "savefig.facecolor": "white", "savefig.transparent": False,
        "axes.unicode_minus": False, "mathtext.fontset": "stix",
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    })
    return selected
