"""The offline download must remain in step with the checked-in gallery."""

from zipfile import ZipFile

import pytest

from tools.bundle_labs import ARCHIVE, NAME, Page, verify, write


def test_downloaded_and_rebuilt_labs(tmp_path):
    verify(ARCHIVE)
    first, second = tmp_path / NAME, tmp_path / "another.zip"
    write(first)
    write(second)
    verify(first)
    assert first.read_bytes() == second.read_bytes()
    with ZipFile(second, "a") as archive:
        archive.writestr("surprise.html", "unlisted")
    with pytest.raises(ValueError, match="Unexpected files"):
        verify(second)


@pytest.mark.parametrize("tag", ["script", "img", "iframe"])
def test_standalone_labs_have_no_remote_dependencies(tag):
    with pytest.raises(ValueError, match="External dependency"):
        Page(f'<{tag} src="https://example.com/remote"></{tag}>')


def test_public_gallery_uses_one_fixed_revision():
    import hashlib
    import re

    from examples._labs import ROOT

    gallery = (ROOT / "docs/gallery/README.md").read_text(encoding="utf-8")
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() in gallery
    pins = set()
    links = set()
    for doc in (ROOT / "README.md", *(ROOT / "docs").rglob("*.md")):
        for url in re.findall(
            r"https://(?:raw(?:cdn)?\.githack\.com|raw\.githubusercontent\.com)/hoechp/ultracomplexmath/[^)\s]+",
            doc.read_text(encoding="utf-8"),
        ):
            prefix, path = url.split("/docs/")
            ref = prefix.split("/")[-1]
            assert re.fullmatch(r"[a-f0-9]{40}", ref), url
            local, _, anchor = path.partition("#")
            file = ROOT / "docs" / local
            assert file.is_file(), url
            if anchor:
                assert f'id="{anchor}"' in file.read_text(encoding="utf-8")
            pins.add(ref)
            links.add(local)
    assert len(pins) == 1
    assert {f"downloads/{NAME}", "gallery/field-loops.html", "gallery/index.html"} <= links
