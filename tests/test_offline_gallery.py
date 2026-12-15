"""All entry points, cross-links, generator inputs and embedded data are deliberate."""

import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

from examples._labs import LABS, ROOT, ROUTES, embed, encode
from examples.labs import render, render_index
from tools.check_labs import compare, parts
from ultracomplexmath import __version__

GALLERY = ROOT / "docs/gallery"


class Links(HTMLParser):
    def __init__(self, path: Path):
        super().__init__()
        self.links: list[str] = []
        self.ids: set[str] = set()
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attribs):
        attrs = dict(attribs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids
            self.ids.add(attrs["id"])
        if tag == "a":
            self.links.append(attrs["href"])
        assert "src" not in attrs
        assert tag not in ("iframe", "link", "object")


def test_catalogue_links_and_offline_contract(tmp_path):
    pages = {p.stem: Links(p) for p in GALLERY.glob("*.html")}
    assert set(pages) == {"index", *LABS}
    assert len({lab.template for lab in LABS.values()}) == len(LABS) == 8
    for name, lab in LABS.items():
        assert (ROOT / f"examples/{lab.template}.html").is_file()
        assert (ROOT / f"docs/{lab.theory}.md").is_file()
        assert (ROOT / f"tests/test_{lab.test}.py").is_file()
        assert "index.html" in pages[name].links
        assert f"{name}.html" in pages["index"].links
        text = (GALLERY / f"{name}.html").read_text(encoding="utf-8")
        assert f"v{__version__}" in text
        assert not re.search(r"__[A-Z_]{3,}__", text)
        assert len(parts(text)[1]) == (2 if name == "field-loops" else 1)
    for _, targets in ROUTES:
        for first, second in zip(targets[:-1], targets[1:], strict=True):
            target, marker, fragment = second.partition("#")
            assert f"{target}.html{marker}{fragment}" in pages[first.partition("#")[0]].links
    for name, page in pages.items():
        for link in page.links:
            if link.startswith("https://"):
                continue
            dst, marker, fragment = link.partition("#")
            target = pages[dst.removesuffix(".html") or name]
            if marker:
                assert fragment in target.ids
    render_index(tmp_path)
    for filename in ("index.html", "assets/focus.svg"):
        assert (GALLERY / filename).read_text(encoding="utf-8") == (tmp_path / filename).read_text(
            encoding="utf-8"
        )


@pytest.mark.parametrize("name", ["polar-motion", "projective-paths", "field-loops"])
def test_regeneration(name, tmp_path):
    render(name, tmp_path)
    filename = f"{name}.html"
    shell, data = parts((tmp_path / filename).read_text(encoding="utf-8"))
    before, sample = parts((GALLERY / filename).read_text(encoding="utf-8"))
    assert shell == before
    compare(data, sample, name)


def test_refuse_ambiguous_template_or_invalid_json():
    with pytest.raises(ValueError):
        encode([float("nan")])
    sample = "</script>π ε î −"
    assert "</script>" not in encode(sample)
    assert json.loads(encode(sample)) == sample
    for template in ("", "twice twice"):
        with pytest.raises(ValueError):
            embed(template, "twice", "data")


def test_semantic_comparison_rejects_changed_mode_and_decision():
    page = (GALLERY / "maxwell.html").read_text(encoding="utf-8")
    _, data = parts(page)
    _, altered = parts(page)
    altered[0]["modes"]["standing"][0][0][0] += 1
    with pytest.raises(ValueError, match="standing"):
        compare(altered, data, "maxwell")
    with pytest.raises(ValueError, match="chosen"):
        compare({"chosen": 2}, {"chosen": 1}, "impact-lab")
