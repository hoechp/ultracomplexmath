"""Discover Markdown documents, validate navigation and run each page as a tutorial."""

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # Checkout-only example modules used by research snippets.

FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})([^\n]*)\n(.*?)^[ \t]*\1[ \t]*$", re.M | re.S)
LINK = re.compile(r"!?\[[^\]\n]*\]\(([^\s)]+)\)")


def without_fences(text):
    return FENCE.sub("", text)


def anchors(text):
    found = set(re.findall(r'<(?:a|span) (?:name|id)="([^"]+)"', text))
    counts = {}
    for heading in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", without_fences(text), re.M):
        slug = "".join(c for c in heading.lower() if c.isalnum() or c in "_ -")
        slug = slug.replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        found.add(f"{slug}-{count}" if count else slug)
    return found


def run_examples(page: Path, text: str) -> int:
    namespace = {"__name__": "__documentation_example__"}
    count = 0
    for block in FENCE.finditer(text):
        language = block[2].strip().lower()
        if language not in {"python", "python3", "py"}:
            continue
        count += 1
        line = text.count("\n", 0, block.start()) + 2
        code = compile("\n" * (line - 1) + block[3], str(page), "exec")
        exec(code, namespace)
    return count


def pages(root: Path):
    return sorted(root.glob("*.md")) + sorted((root / "docs").rglob("*.md"))


def check_pages(root: Path):
    sources = {p: p.read_text(encoding="utf-8") for p in pages(root)}
    edges = {p: set() for p in sources}
    checked = 0
    errors = []
    for page, source in sources.items():
        name = page.relative_to(root)
        text = without_fences(source)
        plain = re.sub(r"`[^`\n]+`", "", text)
        if re.search(r"\\(?:\[|\]|\(|\))", plain):
            errors.append(f"{name}: use GitHub math delimiters")
        if r"\operatorname{" in source:
            errors.append(f"{name}: use mathrm for named operators in GitHub mathematics")
        if any(r"\begin{" in eq for eq in re.findall(r"\$\$(.*?)\$\$", plain, re.S)):
            errors.append(f"{name}: matrices and cases need a math fence to retain row breaks")
        if text.count("$$") % 2:
            errors.append(f"{name}: unpaired display math delimiter")
        if len(re.findall(r"^[ \t]*(?:`{3,}|~{3,})", source, re.M)) != 2 * len(
            FENCE.findall(source)
        ):
            errors.append(f"{name}: unclosed or unsupported code fence")
        for target in LINK.findall(text):
            parts = urlsplit(target)
            if parts.scheme or parts.netloc:
                continue
            dest = (page.parent / unquote(parts.path)).resolve() if parts.path else page
            checked += 1
            if not dest.exists():
                errors.append(f"{name}: missing {target}")
                continue
            if dest.is_dir():
                dest = dest / "README.md"
            if dest in sources:
                edges[page].add(dest)
            if parts.fragment:
                anchor = unquote(parts.fragment)
                if dest.suffix == ".md" and anchor not in anchors(sources[dest]):
                    errors.append(f"{name}: missing anchor {target}")
                if dest.suffix == ".html" and f'id="{anchor}"' not in dest.read_text(
                    encoding="utf-8"
                ):
                    errors.append(f"{name}: missing HTML target {target}")
    reached = {root / "docs/README.md"}
    for _ in range(2):
        reached |= {other for p in reached for other in edges[p]}
    for missing in sorted(sources.keys() - reached):
        errors.append(f"{missing.relative_to(root)}: more than two links from docs/README.md")
    if errors:
        raise SystemExit("\n".join(errors))
    return sources, checked


def main():
    sources, checked = check_pages(ROOT)
    counts = [run_examples(page, text) for page, text in sources.items()]
    print(
        f"Checked {checked} local links/anchors in {len(sources)} pages and {sum(counts)} examples on {sum(n > 0 for n in counts)} pages"
    )


if __name__ == "__main__":
    main()
