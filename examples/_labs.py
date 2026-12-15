"""Catalogue and offline shell shared by all eight experiments."""

from __future__ import annotations

import json
from dataclasses import dataclass
from html import escape
from pathlib import Path

from ultracomplexmath import __version__

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "examples/guide"
REPOSITORY = "https://github.com/hoechp/ultracomplexmath/blob/master"


@dataclass(frozen=True)
class Lab:
    title: str
    question: str
    action: str
    check: str
    template: str
    theory: str
    test: str
    onward: str
    needs_numpy: bool = False


LABS = {
    "field-loops": Lab(
        "Field loops",
        "Which focus comes back?",
        "Mark one focus and follow the loop around +1.",
        "The same electric ellipse can return with the other focus marked. Enclose both points instead. Does the mark detect the change of sign in both channels?",
        "field_loops",
        "focus",
        "loop_experiment",
        "polar-motion",
    ),
    "polar-motion": Lab(
        "Winding & motion",
        "Can the square root remember a loop?",
        "Turn just one phase through 360°, then go round again.",
        "One turn changes the sign in a winding channel. Two restore it. Wind both channels and compare the mixed coefficients after one turn.",
        "polar_motion",
        "polar-motion",
        "polar_motion",
        "lab",
    ),
    "lab": Lab(
        "Two modes",
        "Can energy move while the total stays fixed?",
        "Move time forward and change the coupling.",
        "The two intensities exchange weight. Their sum stays one. At fixed time, compare the gold tangent with a small increase and decrease in coupling.",
        "gallery_lab",
        "gallery/README",
        "gallery",
        "projective-paths",
        True,
    ),
    "projective-paths": Lab(
        "Through the pole",
        "What survives a vanishing denominator?",
        "Cross a pole and reverse the direction.",
        "A reciprocal chart keeps the same projective point finite. Reverse the sweep. Hysteresis can change the chart without changing the represented state.",
        "projective_paths",
        "unified-geometry",
        "projective_path",
        "four-bar",
    ),
    "four-bar": Lab(
        "Four bars",
        "Which velocity can the mechanism follow?",
        "Move the crank to a collinear position.",
        "The linear constraints loosen at dead centre. Test a velocity against the next constraint, then move one step away and compare the branches.",
        "four_bar",
        "four-bar",
        "exact_framework",
        "five-experiments",
    ),
    "five-experiments": Lab(
        "Five experiments",
        "What disappears when you project?",
        "Switch from roots to light and change a phase.",
        "A relative phase moves the polarized state. Change the polarized fraction to zero. Does the same retarder still change any Stokes parameter?",
        "five_experiments",
        "five-experiments",
        "five_experiments",
        "impact-lab",
    ),
    "maxwell": Lab(
        "Linked light",
        "Does a local energy peak travel with the field?",
        "Compare a traveling mode with a standing wave.",
        "Energy moves between antinodes in the standing wave. Compare the flux in the xz slice with a traveling wave of uniform energy density. For a different field, track a marked focus on the z = 0 plane.",
        "maxwell",
        "maxwell",
        "maxwell",
        "five-experiments#light",
    ),
    "impact-lab": Lab(
        "Engineering lab",
        "Which measurement distinguishes two parameters?",
        "Open Diagnostics and remove the low frequencies.",
        "The fit is fixed. The uncertainty changes with the retained observations. Restore the low frequencies and compare the two log-parameter uncertainties.",
        "impact_lab",
        "gallery/impact",
        "impact_models",
        "field-loops",
        True,
    ),
}

ROUTES = (
    ("Predict a return", ("field-loops", "polar-motion", "lab")),
    ("Change coordinates", ("projective-paths", "four-bar", "five-experiments")),
    ("Measure a field", ("maxwell", "five-experiments#light", "impact-lab")),
)


def link(target: str, text: str | None = None) -> str:
    name, marker, anchor = target.partition("#")
    label = text or ("Stokes parameters" if anchor == "light" else LABS[name].title)
    return f'<a href="{name}.html{marker}{anchor}">{escape(label)}</a>'


def encode(data: object) -> str:
    """JSON inside either an inert script or a JavaScript assignment."""
    return json.dumps(data, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")


def embed(template: str, marker: str, replacement: str) -> str:
    if template.count(marker) != 1:
        raise ValueError(f"Expected one occurrence of {marker!r}")
    return template.replace(marker, replacement)


def write_lab(
    output: Path, lab_id: str, marker: str, data: object, *, parts: dict[str, str] | None = None
) -> None:
    lab = LABS[lab_id]
    page = (ROOT / f"examples/{lab.template}.html").read_text(encoding="utf-8")
    for item, content in (parts or {}).items():
        page = embed(page, item, content)
    page = embed(page, marker, encode(data))
    css = (GUIDE / "navigation.css").read_text(encoding="utf-8")
    page = embed(
        page,
        "</head>",
        f'<meta name="generator" content="ultracomplexmath {__version__}">\n<style>{css}</style>\n</head>',
    )
    entry = (
        ""
        if lab_id == "field-loops"
        else (
            f'<div class="ucm-prompt"><strong>{escape(lab.question)}</strong> {escape(lab.action)}</div>'
        )
    )
    top = f"""<div class="ucm-bar" role="navigation" aria-label="Gallery">
<div class="ucm-row"><a href="index.html">← Ultracomplex Math</a>
<span>{escape(lab.title)} · v{__version__}</span></div></div>{entry}"""
    extra = link("field-loops", "Focus experiment · z = 0") if lab_id == "maxwell" else ""
    if lab_id == "five-experiments":
        extra = link("maxwell", "Explore the field")
    bottom = f"""<div class="ucm-end" role="navigation" aria-label="Explore further">
<div class="ucm-row"><div><strong>Try a second run</strong>
<p>{escape(lab.check)}</p></div>
<div class="ucm-links">{extra}<a href="{REPOSITORY}/docs/{lab.theory}.md">Derivation on GitHub ↗</a>
<a href="index.html">All labs</a><span>Next · {link(lab.onward)} →</span></div></div></div>"""
    page = embed(page, "<body>", "<body>\n" + top)
    page = embed(page, "</body>", bottom + "\n</body>")
    output.write_text(page, encoding="utf-8", newline="\n")
