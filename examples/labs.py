"""Build the offline catalogue, or one standalone HTML experiment."""

from __future__ import annotations

import argparse
from html import escape
from importlib import import_module
from pathlib import Path

from examples._labs import GUIDE, LABS, ROOT, ROUTES, embed, link, write_lab
from ultracomplexmath import __version__


def write_impact(output: Path, data: object) -> None:
    write_lab(
        output,
        "impact-lab",
        "__IMPACT_DATA__",
        data,
        parts={
            "__HOLDOUT_PANEL__": (GUIDE / "detector.html").read_text(encoding="utf-8"),
            "__HOLDOUT_SCRIPT__": (GUIDE / "detector.js").read_text(encoding="utf-8"),
        },
    )


def render(name: str, folder: Path) -> None:
    output = folder / f"{name}.html"
    if name == "lab":
        from examples.gallery_models import mode_data

        write_lab(output, name, "/*__ULTRA_DATA__*/", mode_data())
    elif name == "impact-lab":
        from examples.impact_data import (
            circuit_data,
            damping_data,
            engineering_data,
            formula_data,
            optical_data,
        )

        data = engineering_data(optical_data(), circuit_data(), damping_data(), formula_data())
        write_impact(output, data)
    else:
        import_module(f"examples.{LABS[name].template}").render(output)


def render_index(folder: Path) -> None:
    from examples.guide_figure import illustration

    svg = illustration()
    (folder / "assets").mkdir(parents=True, exist_ok=True)
    (folder / "assets/focus.svg").write_text(svg, encoding="utf-8", newline="\n")
    page = (GUIDE / "index.html").read_text(encoding="utf-8")
    rows = []
    for number, (title, targets) in enumerate(ROUTES, 1):
        steps = []
        for target in targets:
            question = (
                "Can a phase be measured?" if target.endswith("#light") else LABS[target].question
            )
            steps.append(f"<li>{link(target)}<p>{escape(question)}</p></li>")
        rows.append(
            f"<section><h2><span>0{number}</span> {escape(title)}</h2><ol>{''.join(steps)}</ol></section>"
        )
    page = embed(page, "__DIAGRAM__", svg)
    page = embed(page, "__ROUTES__", "\n".join(rows))
    page = embed(page, "__VERSION__", __version__)
    (folder / "index.html").write_text(page, encoding="utf-8", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "docs/gallery")
    parser.add_argument("--only", choices=["index", *LABS])
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.only is None and any(lab.needs_numpy for lab in LABS.values()):
        try:
            import_module("numpy")
        except ImportError as exc:
            raise SystemExit(
                "Install NumPy for the complete collection, or use --only field-loops."
            ) from exc
    for name in LABS if args.only is None else [args.only]:
        if name != "index":
            render(name, args.output)
            print(f"Wrote {name}.html", flush=True)
    if args.only in (None, "index"):
        render_index(args.output)
        print("Wrote index.html and assets/focus.svg")


if __name__ == "__main__":
    main()
