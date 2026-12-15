"""Documentation is discovered, linked and executed in page order."""

import pytest

from tools.check_docs import check_pages, run_examples


def test_discover_and_execute_gallery_pages(tmp_path):
    gallery = tmp_path / "docs/gallery"
    gallery.mkdir(parents=True)
    index = tmp_path / "docs/README.md"
    index.write_text("[Example](gallery/new.md)\n", encoding="utf-8")
    page = gallery / "new.md"
    page.write_text("```python\nx = 2\n```\n\n~~~py\nassert x == 2\n~~~\n", encoding="utf-8")
    pages, links = check_pages(tmp_path)
    assert links == 1
    assert run_examples(page, pages[page]) == 2
    with pytest.raises(NameError, match="missing_input"):
        run_examples(page, pages[page] + "\n```python\nmissing_input\n```\n")
    with pytest.raises(NameError, match="x"):
        run_examples(index, "```python3\nassert x\n```\n")
    index.write_text("Disconnected\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="more than two"):
        check_pages(tmp_path)


def test_reject_legacy_math_outside_code(tmp_path):
    (tmp_path / "docs").mkdir()
    page = tmp_path / "docs/README.md"
    page.write_text("\\[ a = b \\]\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="math delimiters"):
        check_pages(tmp_path)
    page.write_text("```text\n\\[ a=b \\]\n```\n", encoding="utf-8")
    check_pages(tmp_path)


def test_signatures_boundaries_and_source_links_are_current():
    from tools.api_reference import OUTPUT, render

    assert OUTPUT.read_text(encoding="utf-8") == render(), (
        "Run python -m tools.api_reference --write"
    )


@pytest.mark.parametrize(
    "broken",
    [
        "a degree-$s$ monomial",
        "the $D$th roots",
        "a display follows\n$$\na+b\n$$\n",
        r"$$X_{i<a}$$",
    ],
)
def test_github_formula_regressions(tmp_path, broken):
    (tmp_path / "docs").mkdir()
    page = tmp_path / "docs/README.md"
    page.write_text(broken, encoding="utf-8")
    with pytest.raises(SystemExit):
        check_pages(tmp_path)
    page.write_text("A monomial of degree $s$.\n\n$$\nX_{i\\lt a}\n$$\n", encoding="utf-8")
    check_pages(tmp_path)
