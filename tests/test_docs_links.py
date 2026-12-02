"""Links between the Markdown files (#133): every relative link points at a file that exists, and every
#anchor at a heading in it, so moving a section can't leave a link behind."""

import re
import unittest
from pathlib import Path
from typing import Dict, List, Set

import helpers  # noqa: F401
from helpers import ROOT

SKIP_DIRS = {".git", "node_modules", "design", "data", "fixtures", "ci-themes", "themes"}
LINK = re.compile(r"(?<!\!)\]\(([^)\s]+)\)|!\[[^\]]*\]\(([^)\s]+)\)|<a href=\"([^\"]+)\"|<img src=\"([^\"]+)\"")


def markdown_files() -> List[Path]:
    found = []
    for path in ROOT.rglob("*.md"):
        parts = set(path.relative_to(ROOT).parts[:-1])
        if not parts & SKIP_DIRS:
            found.append(path)
    return sorted(found)


def without_code(text: str) -> str:
    """The text with fenced code blocks and inline code removed (links there aren't links)."""
    text = re.sub(r"(?ms)^```.*?^```", "", text)
    return re.sub(r"`[^`\n]*`", "", text)


def slug(heading: str) -> str:
    """The anchor GitHub gives a heading."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


_anchors: Dict[Path, Set[str]] = {}


def anchors(path: Path) -> Set[str]:
    if path not in _anchors:
        seen: Dict[str, int] = {}
        found = set()
        text = re.sub(r"(?ms)^```.*?^```", "", path.read_text(encoding="utf-8"))
        for heading in re.findall(r"(?m)^#{1,6} +(.+?) *#*$", text):
            base = slug(heading)
            count = seen.get(base, 0)
            found.add(base if count == 0 else f"{base}-{count}")
            seen[base] = count + 1
        _anchors[path] = found
    return _anchors[path]


class LinkTests(unittest.TestCase):
    def test_the_guides_exist(self):
        for name in ("settings", "install", "weather", "places", "map", "sensors", "display"):
            self.assertTrue((ROOT / "docs" / f"{name}.md").is_file(), name)
        self.assertGreater(len(markdown_files()), 15)

    def test_every_relative_link_and_anchor_resolves(self):
        for path in markdown_files():
            text = without_code(path.read_text(encoding="utf-8"))
            for match in LINK.finditer(text):
                target = next(group for group in match.groups() if group)
                # Other sites, and GitHub pages such as ../../issues (relative to the repository page)
                if re.match(r"[a-z]+:", target) or target.startswith("../../"):
                    continue
                file_part, _, anchor = target.partition("#")
                with self.subTest(file=str(path.relative_to(ROOT)), link=target):
                    linked = (path.parent / file_part).resolve() if file_part else path
                    self.assertTrue(linked.exists(), f"{target} does not exist")
                    if anchor and linked.suffix == ".md":
                        self.assertIn(anchor, anchors(linked), f"no heading for #{anchor} in {linked.name}")

    def test_the_readme_stays_short(self):
        # The front page; the reference sections live in docs/ (#133)
        lines = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
        self.assertLess(len(lines), 150)


if __name__ == "__main__":
    unittest.main()
