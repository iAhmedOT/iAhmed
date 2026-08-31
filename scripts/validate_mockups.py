#!/usr/bin/env python3
"""Validate the sole disposable portfolio mockup against its approval brief."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re


ROOT = Path(__file__).resolve().parents[1]
SKETCHES = ROOT / "sketches"
VARIANT = "004-current-elevated"
REJECTED_VARIANTS = (
    "001-diagnostic-layers",
    "002-systems-blueprint",
    "003-precision-gallery",
)
REMOTE_PREFIXES = ("http://", "https://", "//")
RESOURCE_TAG_ATTRIBUTES = {
    "audio": ("src",),
    "embed": ("src",),
    "iframe": ("src",),
    "image": ("href", "xlink:href"),
    "img": ("src", "srcset"),
    "link": ("href",),
    "object": ("data",),
    "script": ("src",),
    "source": ("src", "srcset"),
    "track": ("src",),
    "use": ("href", "xlink:href"),
    "video": ("src", "poster"),
}


class MockupParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.h1_count = 0
        self.article_count = 0
        self.mailto_links = 0
        self.remote_resources: list[str] = []
        self.local_resources: list[str] = []
        self.inline_styles: list[str] = []
        self.section_ids: list[str] = []
        self.theme_options: list[str] = []
        self.viewport_content = ""
        self.theme_status_is_live = False
        self._theme_select_depth = 0
        self._current_tag = ""
        self._definition_terms: list[str] = []
        self._text_parts: list[str] = []

    @property
    def definition_terms(self) -> list[str]:
        return [value.strip() for value in self._definition_terms if value.strip()]

    @property
    def body_text(self) -> str:
        return " ".join(" ".join(self._text_parts).split())

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        self._current_tag = tag
        if tag == "h1":
            self.h1_count += 1
        if tag == "article":
            self.article_count += 1
        if tag == "section":
            self.section_ids.append(values.get("id", ""))
        if tag == "a" and values.get("href", "").startswith("mailto:"):
            self.mailto_links += 1
        if tag == "meta" and values.get("name", "").lower() == "viewport":
            self.viewport_content = values.get("content", "")
        if tag == "select" and values.get("id") == "theme-preview":
            self._theme_select_depth = 1
        elif self._theme_select_depth:
            self._theme_select_depth += 1
        if tag == "option" and self._theme_select_depth:
            self.theme_options.append(values.get("value", ""))
        if values.get("id") == "theme-status":
            classes = set(values.get("class", "").split())
            self.theme_status_is_live = (
                values.get("aria-live") == "polite"
                and "visually-hidden" in classes
                and "hidden" not in values
            )
        if values.get("style"):
            self.inline_styles.append(values["style"])

        for attr in RESOURCE_TAG_ATTRIBUTES.get(tag, ()):
            raw_value = values.get(attr, "")
            candidates = [raw_value]
            if attr == "srcset":
                candidates = [part.strip().split()[0] for part in raw_value.split(",") if part.strip()]
            for candidate in candidates:
                if not candidate or candidate.startswith(("data:", "#")):
                    continue
                if candidate.startswith(REMOTE_PREFIXES):
                    self.remote_resources.append(candidate)
                else:
                    self.local_resources.append(candidate)

    def handle_endtag(self, tag: str) -> None:
        if self._theme_select_depth:
            self._theme_select_depth -= 1
        self._current_tag = ""

    def handle_data(self, data: str) -> None:
        if self._current_tag not in {"script", "style"}:
            self._text_parts.append(data)
        if self._current_tag == "dt":
            self._definition_terms.append(data)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def strip_comments(value: str) -> str:
    without_html = re.sub(r"<!--.*?-->", "", value, flags=re.DOTALL)
    return re.sub(r"/\*.*?\*/", "", without_html, flags=re.DOTALL)


def strip_javascript_comments(value: str) -> str:
    without_blocks = re.sub(r"/\*.*?\*/", "", value, flags=re.DOTALL)
    return re.sub(r"(^|\s)//[^\n]*", r"\1", without_blocks)


def media_block(styles: str, condition: str) -> str:
    match = re.search(rf"@media\s*\({condition}\)\s*\{{", styles)
    require(match is not None, f"Missing media query: {condition}")
    assert match is not None
    depth = 1
    cursor = match.end()
    while cursor < len(styles) and depth:
        if styles[cursor] == "{":
            depth += 1
        elif styles[cursor] == "}":
            depth -= 1
        cursor += 1
    require(depth == 0, f"Unclosed media query: {condition}")
    return styles[match.end():cursor - 1]


def css_urls(styles: str) -> list[str]:
    return [
        match.group(1).strip().strip("'\"")
        for match in re.finditer(r"url\(\s*([^)]*?)\s*\)", styles, flags=re.IGNORECASE)
    ]


def css_rules(block: str) -> dict[str, str]:
    rules: dict[str, str] = {}
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", block):
        declarations = " ".join(match.group(2).split())
        for selector in match.group(1).split(","):
            rules[" ".join(selector.split())] = declarations
    return rules


def executable_script_bodies(html: str) -> list[str]:
    matches = list(re.finditer(r"<script(?P<attrs>[^>]*)>(?P<body>.*?)</script>", html, flags=re.DOTALL | re.IGNORECASE))
    require(bool(matches), "Mockup lacks executable JavaScript")
    bodies: list[str] = []
    executable_types = {"", "text/javascript", "application/javascript", "module"}
    for match in matches:
        attrs = match.group("attrs")
        type_match = re.search(r"\btype\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+))", attrs, flags=re.IGNORECASE)
        script_type = ""
        if type_match is not None:
            script_type = next((value for value in type_match.groups() if value is not None), "").lower()
        require(script_type in executable_types, f"Non-executable script type is not allowed: {script_type or '(empty)'}")
        bodies.append(match.group("body"))
    return bodies


def validate_local_resource(resource: str, html_path: Path) -> None:
    path = urlsplit(resource).path
    if path.startswith("/"):
        resolved = (ROOT / path.lstrip("/")).resolve()
    else:
        resolved = (html_path.parent / path).resolve()
    try:
        resolved.relative_to(ROOT.resolve())
    except ValueError:
        require(False, f"Local resource escapes repository root: {resource}")
    require(resolved.is_file(), f"Missing local resource referenced by mockup: {resource}")


def main() -> None:
    candidate_directories = sorted(path.name for path in SKETCHES.iterdir() if path.is_dir())
    require(candidate_directories == [VARIANT], f"Approval set must contain only {VARIANT}; found {candidate_directories}")
    for rejected in REJECTED_VARIANTS:
        require(not (SKETCHES / rejected).exists(), f"Rejected direction still exists: {rejected}")

    directory = SKETCHES / VARIANT
    html_path = directory / "index.html"
    readme_path = directory / "README.md"
    brief_path = ROOT / "design-system" / "BRIEF.md"
    for path in (html_path, readme_path, brief_path):
        require(path.is_file(), f"Missing {path.relative_to(ROOT)}")

    raw_html = html_path.read_text(encoding="utf-8")
    html = strip_comments(raw_html)
    readme = readme_path.read_text(encoding="utf-8")
    brief = brief_path.read_text(encoding="utf-8")
    parser = MockupParser()
    parser.feed(html)

    styles = "\n".join(re.findall(r"<style(?:\s[^>]*)?>(.*?)</style>", html, flags=re.DOTALL | re.IGNORECASE))
    scripts = strip_javascript_comments("\n".join(executable_script_bodies(html)))

    require(html_path.stat().st_size <= 80_000, f"{VARIANT} exceeds the 80 KB mockup budget")
    require(len(parser.body_text.split()) >= 350, f"{VARIANT} lacks substantive rendered content")
    require(parser.h1_count == 1, f"{VARIANT} must contain exactly one H1")
    require(parser.article_count >= 6, f"{VARIANT} lacks substantive evidence articles")
    require(parser.mailto_links >= 1, f"{VARIANT} needs an immediate email path")
    require(parser.viewport_content == "width=device-width, initial-scale=1", f"{VARIANT} has incorrect viewport metadata")
    require(parser.section_ids[:3] == ["top", "qa", "experience"], "Location Framework QA must be the first major proof after the hero")
    require(parser.definition_terms[:3] == ["1200+", "98/100", "150+"], "Required proof values changed or moved")
    for phrase in ("Location Framework QA Test Engineer", "KXSF Radio V2", "AI Output Review Tool", "Agent-based engineering workflows"):
        require(phrase in parser.body_text, f"Missing evidence-bound content: {phrase}")

    require(parser.theme_options == ["auto", "day", "night"], "Theme preview must expose Auto, Day, and Night options")
    require(parser.theme_status_is_live, "Theme status must be a visually hidden polite live region")
    require(bool(re.search(r":focus-visible\s*\{[^}]*outline", styles)), f"{VARIANT} lacks an actual focus-visible treatment")
    reduced_motion = media_block(styles, r"prefers-reduced-motion\s*:\s*reduce")
    reduced_rules = css_rules(reduced_motion)
    require("animation: none !important" in reduced_rules.get("*", ""), f"{VARIANT} reduced-motion universal rule lacks animation suppression")
    require("display: none" in reduced_rules.get(".diagnostic .pulse", ""), f"{VARIANT} reduced-motion pulse rule lacks display suppression")
    require("transform: none" in reduced_rules.get(".portrait-frame", ""), f"{VARIANT} reduced-motion portrait rule lacks transform suppression")
    mobile_match = re.search(r"@media\s*\(max-width\s*:\s*(?:[3-7]\d\d)px\)\s*\{", styles)
    require(mobile_match is not None, f"{VARIANT} lacks an actual mobile breakpoint")
    assert mobile_match is not None
    mobile_condition = re.search(r"max-width\s*:\s*(?:[3-7]\d\d)px", mobile_match.group(0))
    require(mobile_condition is not None, f"{VARIANT} lacks a parseable mobile breakpoint")
    assert mobile_condition is not None
    mobile = media_block(styles, re.escape(mobile_condition.group(0)))
    mobile_rules = css_rules(mobile)
    require("display: none" in mobile_rules.get(".nav", ""), f"{VARIANT} mobile navigation rule lacks display suppression")
    require("padding:" in mobile_rules.get(".hero", "") and "border-radius:" in mobile_rules.get(".hero", ""), f"{VARIANT} mobile hero rule lacks effective responsive behavior")
    require("grid-template-columns: 1fr" in mobile_rules.get(".proof-line", ""), f"{VARIANT} mobile proof rule lacks single-column behavior")
    require(not re.search(r"@import\s+(?:url\()?\s*['\"]?(?:https?:)?//", styles, flags=re.IGNORECASE), "Remote CSS @import is not allowed")
    require(not re.search(r"url\(\s*['\"]?(?:https?:)?//", styles, flags=re.IGNORECASE), "Remote CSS url() resource is not allowed")
    require(not parser.remote_resources, f"{VARIANT} has remote UI resources: {parser.remote_resources}")
    all_css_urls = css_urls(styles + "\n" + "\n".join(parser.inline_styles))
    remote_css_urls = [value for value in all_css_urls if value.startswith(REMOTE_PREFIXES)]
    require(not remote_css_urls, f"{VARIANT} has remote CSS resources: {remote_css_urls}")
    local_css_urls = [value for value in all_css_urls if value and not value.startswith(("data:", "#") + REMOTE_PREFIXES)]
    for resource in parser.local_resources + local_css_urls:
        validate_local_resource(resource, html_path)

    executable_theme_patterns = (
        r"new\s+URLSearchParams\(location\.search\)\.get\(['\"]theme['\"]\)",
        r"requested\s*===\s*['\"]day['\"]\s*\|\|\s*requested\s*===\s*['\"]night['\"]",
        r"getHours\(\)\s*>=\s*7\s*&&\s*new\s+Date\(\)\.getHours\(\)\s*<\s*19",
        r"document\.documentElement\.dataset\.theme\s*=\s*(?:resolved|theme)",
        r"document\.documentElement\.dataset\.mode\s*=\s*mode",
        r"select\.addEventListener\(['\"]change['\"]",
    )
    for pattern in executable_theme_patterns:
        require(bool(re.search(pattern, scripts)), f"Theme implementation is missing executable behavior: {pattern}")
    require("innerHTML" not in scripts and "document.write" not in scripts, f"{VARIANT} uses an unsafe DOM sink")

    require(readme.startswith("# Elevated Current\n"), "README must use the approved candidate name: Elevated Current")
    require("theme=day" in readme and "theme=night" in readme, "README lacks deterministic theme review guidance")
    require("**Elevated Current** is the sole remaining redesign direction for approval." in brief, "Brief does not name Elevated Current as the sole candidate")
    require("requests a hybrid" not in brief, "Brief still permits the rejected hybrid")
    require("hybrid" not in parser.body_text.lower(), "Candidate HTML still presents a rejected hybrid")
    require("hybrid" not in readme.lower(), "Candidate README still presents a rejected hybrid")
    for rejected_label in ("Diagnostic Layers", "Systems Blueprint", "Precision Gallery", "proposed hybrid"):
        require(rejected_label in brief, f"Brief does not record rejection of {rejected_label}")
    require("must not be presented as candidates" in brief, "Brief lacks the rejected-direction presentation boundary")
    require("blocked until Ahmed explicitly approves Elevated Current" in brief, "Brief lacks the production approval gate")

    print(f"PASS {VARIANT}: sole candidate, {html_path.stat().st_size} bytes, structural and resource contract verified")


if __name__ == "__main__":
    main()
