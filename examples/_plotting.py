"""Visual identity and PNG export shared by the optional renderers."""

from __future__ import annotations

import io

import matplotlib.pyplot as plt
from PIL import Image

BG = "#090e1d"
PANEL = "#10192b"
FG = "#ecf0ff"
MUTED = "#99aac8"
CYAN = "#59e0df"
PURPLE = "#b795ff"
GOLD = "#ffcf7b"
PINK = "#ff7ba8"
COLORS = [CYAN, PURPLE, GOLD, PINK, "#75b3ff", "#b8ed9a", "#ef9bff", "#ff997b"]
LABELS = ["1", "j", "i", "ij", "ε", "εj", "εi", "εij"]


def configure():
    plt.rcParams.update(
        {
            "figure.facecolor": BG,
            "axes.facecolor": PANEL,
            "savefig.facecolor": BG,
            "text.color": FG,
            "axes.labelcolor": MUTED,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.edgecolor": "#29354d",
            "grid.color": "#394861",
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 14,
            "axes.titleweight": "bold",
        }
    )


def title(fig, number, heading, subtitle):
    fig.text(
        0.045, 0.949, f"ULTRACOMPLEX MATH   /   {number}", fontsize=9, color=CYAN, weight="bold"
    )
    fig.text(0.045, 0.891, heading, fontsize=25, weight="bold")
    fig.text(0.045, 0.844, subtitle, fontsize=10.5, color=MUTED)


def footer(fig, text):
    fig.text(0.045, 0.035, text, color=MUTED, fontsize=9)
    fig.text(
        0.957, 0.035, "i² = −1   ·   j² = +1   ·   ε² = 0", ha="right", color=MUTED, fontsize=9
    )


def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.26, linewidth=0.65)


def save(fig, path):
    raw = io.BytesIO()
    fig.savefig(raw, format="png", dpi=135)
    plt.close(fig)
    raw.seek(0)
    encoded = io.BytesIO()
    with Image.open(raw) as im:
        im.convert("RGB").save(encoded, format="PNG", optimize=True)
    path.write_bytes(encoded.getvalue())
    with Image.open(path) as im:
        im.verify()
    print(f"Rendered {path}", flush=True)
