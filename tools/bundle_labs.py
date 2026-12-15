"""Package the eight offline labs and verify the checked-in versioned ZIP."""

import argparse
import hashlib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from examples._labs import LABS, ROOT
from ultracomplexmath import __version__

GALLERY = ROOT / "docs/gallery"
NAME = f"ultracomplexmath-labs-{__version__}.zip"
ARCHIVE = ROOT / "docs/downloads" / NAME


class Page(HTMLParser):
    def __init__(self, source: str):
        super().__init__()
        self.links = []
        self.ids = set()
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.add(values["id"])
        if tag == "a" and "href" in values:
            target = urlsplit(values["href"])
            if not target.scheme and not target.netloc:
                self.links.append(target)
        if tag in ("script", "link", "img", "audio", "video", "source", "iframe"):
            resource = values.get("src") or values.get("href")
            if resource and not resource.startswith("data:"):
                raise ValueError(f"External dependency in standalone lab: {resource}")


def contents(folder: Path) -> dict[str, bytes]:
    """Fail if a local link, fragment, version label or offline resource is missing."""
    names = ["index.html", *(f"{name}.html" for name in LABS)]
    files = {}
    pages = {}
    for name in names:
        text = (folder / name).read_text(encoding="utf-8")
        if f"v{__version__}" not in text:
            raise ValueError(f"Wrong version label in {name}")
        pages[name] = Page(text)
        files[name] = text.encode("utf-8")
    for name, page in pages.items():
        targets = {link.path for link in page.links}
        required = set(names[1:]) if name == "index.html" else {"index.html"}
        if not required <= targets:
            raise ValueError(f"Incomplete navigation in {name}")
        for link in page.links:
            target = pages.get(link.path or name)
            if not target or (link.fragment and link.fragment not in target.ids):
                raise ValueError(f"Missing destination {link.geturl()} in {name}")
    files["assets/focus.svg"] = (folder / "assets/focus.svg").read_text(encoding="utf-8").encode()
    files["LICENSE"] = (ROOT / "LICENSE").read_text(encoding="utf-8").encode()
    files["README.txt"] = (
        f"Ultracomplex Math {__version__} by Philipp Kolodziej\n\n"
        "Extract this folder and open index.html in your browser.\n"
        "Eight experiments work offline. No installation or server is required.\n"
        "Only the optional links to the repository and derivations need the internet.\n\n"
        "Source: https://github.com/hoechp/ultracomplexmath\n"
    ).encode()
    files["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    ).encode()
    return files


def write(target: Path, folder: Path = GALLERY) -> None:
    files = contents(folder)
    target.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target, "w") as archive:
        for name, data in files.items():
            entry = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)


def verify(target: Path = ARCHIVE, folder: Path = GALLERY) -> None:
    expected = contents(folder)
    with ZipFile(target) as archive:
        if sorted(archive.namelist()) != sorted(expected):
            raise ValueError("Unexpected files in the offline package")
        for name, data in expected.items():
            if archive.read(name) != data:
                raise ValueError(f"Offline copy of {name} has drifted")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Rebuild the specified ZIP")
    parser.add_argument("--output", type=Path, default=ARCHIVE)
    args = parser.parse_args()
    if args.write:
        write(args.output)
    verify(args.output)
    print(f"{hashlib.sha256(args.output.read_bytes()).hexdigest()}  {args.output.name}")
