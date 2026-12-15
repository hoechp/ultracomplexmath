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
