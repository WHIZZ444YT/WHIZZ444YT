"""Validate the profile README and referenced SVG assets with the standard library."""

import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SVG = "{http://www.w3.org/2000/svg}"
COLORS = set("""
080D16 111C2D 304057 E2E8F0 A9B7CC E5CF9D 2DD4BF F87171 26374D
F8FAFC EDF2F7 B7C4D3 43566B 74551F 0F766E B83B45 C9D5E2
""".split())
MARKDOWN_LINK = re.compile(r"(!?)\[([^\]\n]+)\]\(([^()\s]+)\)")
SENSITIVE = re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,}|AKIA[A-Z0-9]{16})\b")
PLACEHOLDER = re.compile(r"\b(?:TODO|FIXME|YOUR_USERNAME|PLACEHOLDER)\b", re.I)


class ProfileHTML(HTMLParser):
    """Check the supported HTML subset and collect navigation and image paths."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.images = []
        self.links = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        allowed = {"img", "source", "picture", "a", "p", "details", "summary", "sub"}
        if tag not in allowed or any(k.startswith("on") or k == "style" for k in attrs):
            self.errors.append(f"Unsupported README markup: {tag}")
        if tag == "img":
            if not attrs.get("alt", "").strip():
                self.errors.append("An HTML image is missing alt text")
            self.images.append(attrs.get("src") or "")
        elif tag == "source":
            if not self.stack or self.stack[-1] != "picture":
                self.errors.append("A source must be inside a picture")
            self.images.append(attrs.get("srcset") or "")
        else:
            self.stack.append(tag)
        if tag == "a":
            self.links.append(attrs.get("href") or "")

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            self.errors.append(f"Unbalanced HTML closing tag: {tag}")


def check_svg(path):
    root = ET.parse(path).getroot()
    if root.tag != SVG + "svg" or not root.get("viewBox") or not root.findtext(SVG + "title"):
        raise ValueError("SVG needs an SVG root, viewBox and title")
    for node in root.iter():
        if node.tag.rsplit("}", 1)[-1] in {"foreignObject", "script", "image", "use", "style"}:
            raise ValueError(f"Disallowed SVG element: {node.tag}")
        for key, value in node.attrib.items():
            if key.startswith("on") or key.endswith("href") or re.search(r"url\((?!#)", value):
                raise ValueError(f"External reference or event attribute: {key}")
            if re.fullmatch(r"#[0-9A-Fa-f]{6}", value) and value[1:].upper() not in COLORS:
                raise ValueError(f"Color is outside the palette: {value}")
        if node.tag == SVG + "animate" and (node.get("repeatCount") or node.get("dur") == "indefinite"):
            raise ValueError("Keep profile motion finite")


def check_external(url):
    try:
        request = Request(url, headers={"User-Agent": "WHIZZ444YT-Profile-Link-Check"})
        with urlopen(request, timeout=7) as response:
            return response.status, url, response.geturl()
    except HTTPError as error:
        return error.code, url, error.geturl()
    except (URLError, TimeoutError, OSError):
        return "unverified", url, url


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--external", action="store_true", help="Also check public HTTPS destinations")
    parser.add_argument("--catalog", type=Path, help="Check the README against a local authoritative catalog")
    args = parser.parse_args()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    html = ProfileHTML()
    html.feed(readme)
    html.close()
    errors = html.errors
    if html.stack:
        errors.append("Unclosed README HTML tags")
    if PLACEHOLDER.search(readme) or SENSITIVE.search(readme):
        errors.append("README contains a placeholder or a token-shaped string")
    headings = re.findall(r"^#{1,6} +(.+?)\s*$", readme, re.M)
    if len(headings) != len(set(headings)) or readme.count("\x60\x60\x60") % 2:
        errors.append("Duplicate headings or unbalanced fenced blocks")
    for is_image, label, target in MARKDOWN_LINK.findall(readme):
        (html.images if is_image else html.links).append(target)
        if not label.strip():
            errors.append(f"Missing link label or image alt text: {target}")

    local_assets = set()
    external = set()
    for target in html.images + html.links:
        route = urlsplit(target)
        if route.scheme == "https" and route.netloc and target in html.links:
            external.add(target)
            continue
        if not target or route.scheme or route.netloc:
            errors.append(f"Unsupported or empty reference: {target!r}")
            continue
        path = (ROOT / unquote(route.path)).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            errors.append(f"Unresolved local path: {target}")
        elif target in html.images:
            local_assets.add(path)

    for folder in ("docs", "scripts", ".github/workflows"):
        for path in (ROOT / folder).glob("*"):
            if path.suffix in {".md", ".py", ".yml"} and SENSITIVE.search(path.read_text(encoding="utf-8")):
                errors.append(f"Token-shaped value in {path.relative_to(ROOT)}")

    docs = ROOT / "docs"
    for doc in docs.glob("*.md"):
        for is_image, label, target in MARKDOWN_LINK.findall(doc.read_text(encoding="utf-8")):
            uri = urlsplit(target)
            if uri.scheme or uri.netloc:
                continue
            path = (doc.parent / unquote(uri.path)).resolve() if uri.path else doc
            if not path.is_relative_to(ROOT) or not path.is_file() or not label.strip():
                errors.append(f"{doc.name}: invalid reference {target!r}")
            elif is_image:
                local_assets.add(path)
    baseline = json.loads((docs / "catalog-baseline.json").read_text(encoding="utf-8"))
    catalog = json.loads(args.catalog.read_text(encoding="utf-8")) if args.catalog else None
    for key, label in (("modules", "concept modules"), ("concepts", "concepts"),
                       ("playbooks", "playbooks"), ("practice", "practice modules")):
        count = baseline["counts"][key]
        if (catalog is not None and count != len(catalog[key])) or not re.search(rf"\b{count} {label}\b", readme):
            errors.append(f"Academy catalog count mismatch for {key}")

    for kind in ("dark", "light", "mobile", "mobile-light"):
        for motion in ("", "-motion"):
            hero = f"assets/banners/hero-{kind}{motion}.svg"
            if hero not in html.images:
                errors.append(f"Missing rendered hero variant: {hero}")
    if readme.count("prefers-reduced-motion: reduce") != 4:
        errors.append("Hero needs a reduced-motion source for each layout and theme")
    unsupported_claim = r"(?:guaranteed returns|verified win rate|live trade signals|risk-free trading)"
    if re.search(unsupported_claim, readme, re.I):
        errors.append("Unsupported financial claim")

    manifest = json.loads((docs / "screenshot-provenance.json").read_text(encoding="utf-8"))
    screenshots = {path.relative_to(ROOT).as_posix() for path in (ROOT / "assets/screenshots").glob("*.webp")}
    if set(manifest) != screenshots or len(screenshots) != 7:
        errors.append("The manifest must cover all seven production screenshots")
    for relative, meta in manifest.items():
        if relative not in screenshots:
            continue
        data = (ROOT / relative).read_bytes()
        if (len(data) < 16 or data[:4] != b"RIFF" or data[8:12] != b"WEBP"
                or hashlib.sha256(data).hexdigest() != meta["sha256"]):
            errors.append(f"Invalid image or checksum: {relative}")
        route = urlsplit(meta["url"])
        if (route.scheme != "https" or route.netloc != "finance-intelligence-os-alpha.vercel.app"
                or meta["url"] not in external or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", meta["captured_date"])):
            errors.append(f"Missing or invalid screenshot provenance: {relative}")

    total = 0
    for path in (ROOT / "assets").rglob("*"):
        if not path.is_file():
            continue
        size = path.stat().st_size
        total += size
        limit = 180_000 if path.suffix == ".webp" else 55_000
        if not size or size > limit:
            errors.append(f"Asset is empty or exceeds its {limit:,}-byte budget: {path.relative_to(ROOT)}")
        if path not in local_assets:
            errors.append(f"Unreferenced asset: {path.relative_to(ROOT)}")
        if path.suffix == ".svg":
            try:
                check_svg(path)
            except (ValueError, ET.ParseError) as error:
                errors.append(f"{path.relative_to(ROOT)}: {error}")
    if not local_assets or total > 1_000_000:
        errors.append("Missing assets or image payload exceeds 1 MB")

    if args.external:
        with ThreadPoolExecutor(max_workers=6) as pool:
            for status, url, destination in pool.map(check_external, sorted(external)):
                suffix = f" -> {destination}" if destination != url else ""
                print(f"{status}: {url}{suffix}")
                if status != "unverified" and urlsplit(destination).netloc != urlsplit(url).netloc:
                    errors.append(f"Unexpected external redirect: {url} -> {destination}")
                if status in {404, 410}:
                    errors.append(f"Destination returned {status}: {url}")
    for error in errors:
        print(error, file=sys.stderr)
    print(f"{len(local_assets)} local assets, {total:,} bytes, {len(external)} public links")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
