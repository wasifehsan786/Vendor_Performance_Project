"""Chart style shared by the notebooks: a dark theme that matches the dashboard.

Series colours are a colour-blind-checked categorical palette for a dark surface, used in a
fixed order. Text always uses the text colours, never a series colour.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from . import config

SURFACE = "#191919"
TEXT, TEXT_2, GRID, AXIS = "#efefef", "#9c9c9c", "#303030", "#474747"
SERIES = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"]
BLUE, ORANGE, AQUA, YELLOW = SERIES[:4]
NEGATIVE, NEUTRAL = "#eb6263", "#6b6b6b"


def style() -> None:
    """Apply the project's chart style to matplotlib."""
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "text.color": TEXT, "axes.labelcolor": TEXT_2, "xtick.color": TEXT_2, "ytick.color": TEXT_2,
        "axes.edgecolor": AXIS, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlesize": 14, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.titlepad": 22, "font.size": 11, "legend.frameon": False,
        "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
        "axes.prop_cycle": plt.cycler(color=SERIES),
        "axes.axisbelow": True, "text.parse_math": False,
    })


def subtitle(ax, text: str) -> None:
    """A grey line under the title that says what the chart shows."""
    ax.text(0, 1.02, text, transform=ax.transAxes, color=TEXT_2, fontsize=10, va="bottom")


def money(value: float, decimals: int = 1) -> str:
    """$1.2M / $34.5K / $67 style labels."""
    a = abs(value)
    sign = "-" if value < 0 else ""
    if a >= 1e9:
        return f"{sign}${a / 1e9:.{decimals}f}B"
    if a >= 1e6:
        return f"{sign}${a / 1e6:.{decimals}f}M"
    if a >= 1e3:
        return f"{sign}${a / 1e3:.{decimals}f}K"
    return f"{sign}${a:,.0f}"


money_axis = FuncFormatter(lambda v, _: money(v, 0))
pct_axis = FuncFormatter(lambda v, _: f"{v:.0%}")


def save(fig, name: str) -> Path:
    """Save a chart to images/ for the README."""
    config.IMAGES_DIR.mkdir(exist_ok=True)
    path = config.IMAGES_DIR / name
    fig.savefig(path)
    return path
