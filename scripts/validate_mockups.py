#!/usr/bin/env python3
"""Validate disposable portfolio mockups against the shared design brief."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
VARIANTS = (
    "001-diagnostic-layers",
    "002-systems-blueprint",
    "003-precision-gallery",
)


class MockupParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.h1_count = 0
        self.buttons = 0
        self.mailto_links = 0
        self.remote_resources: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        if tag == "h1":
            self.h1_count += 1
        elif tag == "button":
            self.buttons += 1
        elif tag == "a" and values.get("href", "").startswith("mailto:"):
            self.mailto_links += 1

        if tag in {"script", "img", "source", "link"}:
            for attr in ("src", "srcset", "href"):
                value = values.get(attr, "")
                if value.startswith(("http://", "https://", "//")):
                    self.remote_resources.append(value)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    for variant in VARIANTS:
        directory = ROOT / "sketches" / variant
        html_path = directory / "index.html"
        readme_path = directory / "README.md"
        require(html_path.is_file(), f"Missing {html_path.relative_to(ROOT)}")
        require(readme_path.is_file(), f"Missing {readme_path.relative_to(ROOT)}")

        html = html_path.read_text(encoding="utf-8")
        parser = MockupParser()
        parser.feed(html)

        require(html_path.stat().st_size <= 80_000, f"{variant} exceeds the 80 KB mockup budget")
        require(parser.h1_count == 1, f"{variant} must contain exactly one H1")
        require(parser.buttons >= 1, f"{variant} needs one meaningful native-button interaction")
        require(parser.mailto_links >= 1, f"{variant} needs an immediate email path")
        require(not parser.remote_resources, f"{variant} has remote UI resources: {parser.remote_resources}")
        require("prefers-reduced-motion" in html, f"{variant} lacks a reduced-motion fallback")
        require('name="viewport"' in html, f"{variant} lacks viewport metadata")
        require("focus-visible" in html, f"{variant} lacks an explicit focus-visible treatment")
        require("innerHTML" not in html and "document.write" not in html, f"{variant} uses an unsafe DOM sink")
        require(bool(re.search(r"@media\s*\([^)]*max-width\s*:\s*(?:[3-7]\d\d)px", html)), f"{variant} lacks a mobile breakpoint")

        print(f"PASS {variant}: {html_path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
