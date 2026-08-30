#!/usr/bin/env python3
"""Fail fast when portfolio discovery and structured-data signals regress."""

from __future__ import annotations

import json
from html.parser import HTMLParser
from pathlib import Path
import struct
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]


class PortfolioParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.meta: list[dict[str, str]] = []
        self.links: list[dict[str, str]] = []
        self.json_ld: list[str] = []
        self._in_json_ld = False
        self._script_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        if tag == "meta":
            self.meta.append(values)
        elif tag == "link":
            self.links.append(values)
        elif tag == "script" and values.get("type") == "application/ld+json":
            self._in_json_ld = True
            self._script_parts = []

    def handle_data(self, data: str) -> None:
        if self._in_json_ld:
            self._script_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_json_ld:
            self.json_ld.append("".join(self._script_parts))
            self._in_json_ld = False


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def jpeg_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    require(data[:2] == b"\xff\xd8", f"{path.name} is not a JPEG")
    offset = 2
    while offset < len(data):
        require(data[offset] == 0xFF, f"Invalid JPEG marker in {path.name}")
        marker = data[offset + 1]
        offset += 2
        if marker in {0xD8, 0xD9}:
            continue
        length = struct.unpack(">H", data[offset : offset + 2])[0]
        if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
            height, width = struct.unpack(">HH", data[offset + 3 : offset + 7])
            return width, height
        offset += length
    raise AssertionError(f"Could not read dimensions from {path.name}")


def main() -> None:
    required_files = [
        "404.html",
        "llms.txt",
        "privacy.html",
        "robots.txt",
        "sitemap.xml",
        "assets/favicon.svg",
        "assets/ahmed-portrait-480.webp",
        "assets/ahmed-portrait-960.webp",
        "assets/og-portfolio.jpg",
    ]
    for relative_path in required_files:
        path = ROOT / relative_path
        require(path.is_file() and path.stat().st_size > 0, f"Missing {relative_path}")

    parser = PortfolioParser()
    homepage = (ROOT / "index.html").read_text(encoding="utf-8")
    parser.feed(homepage)
    for proof_point in ("1200+", "98/100", "150+"):
        require(proof_point in homepage, f"Static proof point is missing: {proof_point}")

    canonical = [item.get("href") for item in parser.links if item.get("rel") == "canonical"]
    require(canonical == ["https://iahmedot.com/"], "Canonical URL is missing or incorrect")

    properties = {item.get("property"): item.get("content") for item in parser.meta if item.get("property")}
    names = {item.get("name"): item.get("content") for item in parser.meta if item.get("name")}
    require(properties.get("og:image") == "https://iahmedot.com/assets/og-portfolio.jpg", "og:image is incorrect")
    require(properties.get("og:image:width") == "1200", "og:image width is incorrect")
    require(properties.get("og:image:height") == "630", "og:image height is incorrect")
    require(names.get("twitter:card") == "summary_large_image", "Twitter card metadata is missing")
    require(names.get("twitter:image:alt") == properties.get("og:image:alt"), "Twitter image alt text is missing")
    require("max-image-preview:large" in (names.get("robots") or ""), "Robots metadata is incomplete")

    require(len(parser.json_ld) == 1, "Expected one JSON-LD block")
    structured_data = json.loads(parser.json_ld[0])
    require(structured_data.get("@context") == "https://schema.org", "JSON-LD context is incorrect")
    graph = structured_data.get("@graph", [])
    graph_types = {node.get("@type") for node in graph}
    require({"Person", "WebSite", "ProfilePage"}.issubset(graph_types), "JSON-LD graph types are incomplete")
    nodes = {node.get("@id"): node for node in graph if node.get("@id")}
    person_id = "https://iahmedot.com/#person"
    website_id = "https://iahmedot.com/#website"
    profile_id = "https://iahmedot.com/#profile"
    require({person_id, website_id, profile_id}.issubset(nodes), "JSON-LD node IDs are incomplete")
    require(nodes[website_id].get("publisher", {}).get("@id") == person_id, "WebSite publisher reference is broken")
    require(nodes[profile_id].get("isPartOf", {}).get("@id") == website_id, "ProfilePage website reference is broken")
    require(nodes[profile_id].get("mainEntity", {}).get("@id") == person_id, "ProfilePage person reference is broken")
    require(nodes[person_id].get("name") == "Ahmed AlOtaibi", "Person name is missing or incorrect")

    sitemap = ET.parse(ROOT / "sitemap.xml")
    locations = {
        node.text
        for node in sitemap.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
    }
    require("https://iahmedot.com/" in locations, "Homepage is missing from sitemap")
    require("https://iahmedot.com/privacy.html" in locations, "Privacy page is missing from sitemap")

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    require("User-agent: *" in robots and "Allow: /" in robots, "robots.txt does not allow public crawling")
    require("Sitemap: https://iahmedot.com/sitemap.xml" in robots, "robots.txt does not advertise the sitemap")

    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    require("Use this site when" in llms, "llms.txt lacks when-to-use guidance")
    require("https://github.com/iAhmedOT" in llms, "llms.txt lacks the verified GitHub profile")

    not_found = (ROOT / "404.html").read_text(encoding="utf-8")
    require('href="/"' in not_found and 'href="/sitemap.xml"' in not_found, "404 page lacks recovery paths")
    require(jpeg_size(ROOT / "assets/og-portfolio.jpg") == (1200, 630), "OG image must be 1200 × 630")

    print(f"Agent-readiness validation passed: {len(required_files)} files, metadata, JSON-LD, sitemap, crawler policy, and recovery paths.")


if __name__ == "__main__":
    main()