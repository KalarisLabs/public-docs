"""Mirror the public Research Agent Skills docs into the Kalaris Labs docs hub."""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path


PRODUCT = "research-agent-skills"
SKIP_TOP_LEVEL = {"docs.json", "llms.txt", "maintainers", "overrides"}
LINK_PATTERN = re.compile(r'(\]\(|\b(?:href|src)=")/(?!/)')
MARKDOWN_LINK = re.compile(r"\]\(/([^\s)#]+)")
# Mintlify does not publish pages with these file names, so a page named like this 404s and fails
# `mint validate`. The sync renames them and rewrites navigation and links to match.
RESERVED_NAMES = {"contributing": "how-to-contribute", "changelog": "release-notes"}


def safe_page(path: str) -> str:
    """Return a page path whose last segment Mintlify will publish."""
    head, _, name = path.rpartition("/")
    renamed = RESERVED_NAMES.get(name.lower())
    return f"{head}/{renamed}" if head and renamed else (renamed or path)


def rewrite_reserved_links(text: str) -> str:
    """Point links at renamed pages, keeping any #anchor."""
    names = "|".join(RESERVED_NAMES)
    pattern = re.compile(rf"(/{PRODUCT}/(?:[^\s)\"'#]*/)?)({names})(?=[)\"'#\s])", re.IGNORECASE)
    return pattern.sub(lambda m: m.group(1) + RESERVED_NAMES[m.group(2).lower()], text)


def prefix_navigation(value: object) -> object:
    """Prefix paths in the source navigation without changing its structure."""
    if isinstance(value, list):
        return [prefix_navigation(item) for item in value]
    if isinstance(value, dict):
        output = {}
        for key, item in value.items():
            if key in {"pages", "root"} and isinstance(item, str):
                output[key] = f"{PRODUCT}/{safe_page(item.lstrip('/'))}"
            elif key == "pages" and isinstance(item, list):
                output[key] = [
                    f"{PRODUCT}/{safe_page(page.lstrip('/'))}" if isinstance(page, str) else prefix_navigation(page)
                    for page in item
                ]
            elif key == "href" and isinstance(item, str) and item.startswith("/"):
                output[key] = f"/{PRODUCT}{item}"
            else:
                output[key] = prefix_navigation(item)
        return output
    return value


def merge_redirects(hub_redirects: list[dict], source_redirects: list[dict]) -> list[dict]:
    """Replace the hub's former-skill redirects with the source's, prefixed; keep every other hub redirect."""
    prefix = f"/{PRODUCT}"
    synced = {prefix + item["source"] for item in source_redirects}
    kept = [
        item
        for item in hub_redirects
        if item["source"] not in synced and not item["source"].startswith(f"{prefix}/skills/")
    ]
    # The hub's own /skills/:slug* rule forwards unprefixed links here, so prefixed sources cover both.
    # A destination on another site stays as it is.
    return kept + [
        {
            **item,
            "source": prefix + item["source"],
            "destination": prefix + item["destination"] if item["destination"].startswith("/") else item["destination"],
        }
        for item in source_redirects
    ]


def validate_site(hub: Path, destination: Path, hub_config: dict) -> None:
    """Check local page targets that Mintlify's product-aware CLI check misses."""
    missing = []

    def exists(target: str) -> bool:
        path = hub / target.lstrip("/")
        return any(
            candidate.is_file()
            for candidate in (
                path,
                path.with_suffix(".md"),
                path.with_suffix(".mdx"),
                path / "index.md",
                path / "index.mdx",
            )
        )

    pages = [hub / "index.md", *destination.rglob("*.md"), *destination.rglob("*.mdx")]
    for page in pages:
        for target in MARKDOWN_LINK.findall(page.read_text(encoding="utf-8")):
            if not exists(target):
                missing.append(f"{page.relative_to(hub)} -> /{target}")

    def walk_navigation(value: object) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                if key == "pages" and isinstance(item, list):
                    for entry in item:
                        if isinstance(entry, str) and not exists(entry):
                            missing.append(f"navigation -> {entry}")
                walk_navigation(item)
        elif isinstance(value, list):
            for item in value:
                walk_navigation(item)

    walk_navigation(hub_config["navigation"])
    for item in hub_config.get("redirects", []):
        if item["source"].startswith(f"/{PRODUCT}/skills/") and item["destination"].startswith("/") and not exists(
            item["destination"]
        ):
            missing.append(f"redirect {item['source']} -> {item['destination']}")
    if missing:
        raise ValueError("Broken documentation paths:\n" + "\n".join(missing[:30]))


def sync(source: Path, hub: Path) -> None:
    source = source.resolve(strict=True)
    hub = hub.resolve(strict=True)
    destination = hub / PRODUCT
    if not (source / "docs.json").is_file():
        raise ValueError(f"Missing docs.json in {source}")
    if destination.resolve() != (hub / PRODUCT).resolve() or destination == source:
        raise ValueError("Unexpected destination")

    # This directory is wholly generated by this script; never remove hub pages.
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir()
    for item in source.iterdir():
        if item.name in SKIP_TOP_LEVEL:
            continue
        target = destination / item.name
        if item.is_dir():
            shutil.copytree(item, target)
        elif item.is_file():
            shutil.copy2(item, target)

    for page in list(destination.rglob("*")):
        if page.suffix in {".md", ".mdx"} and page.is_file() and page.stem.lower() in RESERVED_NAMES:
            page.rename(page.with_name(RESERVED_NAMES[page.stem.lower()] + page.suffix))

    for page in destination.rglob("*"):
        if page.suffix not in {".md", ".mdx"} or not page.is_file():
            continue
        original = page.read_text(encoding="utf-8")
        updated = rewrite_reserved_links(LINK_PATTERN.sub(rf"\1/{PRODUCT}/", original))
        if updated != original:
            page.write_text(updated, encoding="utf-8")

    source_config = json.loads((source / "docs.json").read_text(encoding="utf-8"))
    config_path = hub / "docs.json"
    hub_config = json.loads(config_path.read_text(encoding="utf-8"))
    products = hub_config["navigation"]["products"]
    product = next(item for item in products if item.get("product") == "Research Agent Skills")
    source_navigation = prefix_navigation(source_config["navigation"])
    for key in ("groups", "tabs", "pages", "anchors", "dropdowns"):
        product.pop(key, None)
    product.update(source_navigation)
    hub_config["redirects"] = merge_redirects(hub_config.get("redirects", []), source_config.get("redirects", []))
    config_path.write_text(json.dumps(hub_config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    validate_site(hub, destination, hub_config)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Source repository's docs directory")
    args = parser.parse_args()
    sync(args.source, Path(__file__).resolve().parents[1])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
