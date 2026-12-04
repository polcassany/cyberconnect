#!/usr/bin/env python3
"""Refresh the static vendor entries from data/vendors.json."""

from html import escape
import json
from pathlib import Path
import re
import struct
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "public" / "vendors" / "index.html"
LOGOS = PAGE.parent / "logos"
# Marks narrower than this are favicon-sized and look soft in a 56px tile, so they fall back to an initial.
MIN_LOGO_PX = 40
# Categories shown first in the browse chips: the work Cyber Connect scopes itself.
CHIP_ORDER = ["assurance", "compliance", "identity", "privacy", "managed"]


def replace_region(page, name, content):
    start = f"<!-- {name}:start -->"
    end = f"<!-- {name}:end -->"
    before, remainder = page.split(start, 1)
    _, after = remainder.split(end, 1)
    indent = before.rsplit("\n", 1)[-1]
    return f"{before}{start}\n{content}\n{indent}{end}{after}"


def options(values):
    return "\n".join(
        f'                <option value="{escape(key)}">{escape(label)}</option>'
        for key, label in values.items()
    )


def official_link(label, url, name):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError(f"{name} must use a public HTTPS source")
    return (
        f'<a href="{escape(url)}">{label}'
        f'<span class="visually-hidden"> for {escape(name)}</span></a>'
    )


def png_width(path):
    header = path.read_bytes()[:24]
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        return 0
    return struct.unpack(">I", header[16:20])[0]


def entry_html(entry, categories, filter_labels, regions):
    slug = entry["id"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"Invalid vendor ID: {slug}")
    name = escape(entry["name"])
    topic_labels = [filter_labels.get(key, categories[key]) for key in entry["categories"]]
    topic_tags = "".join(f"<span>{escape(label)}</span>" for label in topic_labels)
    geography = ", ".join(regions[key] for key in entry["regions"])
    kinds = " ".join(entry["kinds"])
    topics = " ".join(entry["categories"])
    areas = " ".join(entry["regions"])

    logo_name = entry.get("logo", slug)
    logo = LOGOS / f"{logo_name}.png" if logo_name else None
    if logo and logo.is_file() and png_width(logo) >= MIN_LOGO_PX:
        mark = (
            f'<img src="/vendors/logos/{escape(logo.name)}" alt="" width="40" height="40" '
            'loading="lazy" decoding="async">'
        )
    else:
        mark = f'<span aria-hidden="true">{escape(entry["name"][0].upper())}</span>'

    links = [official_link("Official website", entry["source"], entry["name"])]
    if entry["locationSource"]:
        links.append(official_link("Locations", entry["locationSource"], entry["name"]))
    sources = "\n".join(f"              {link}" for link in links)
    return f'''          <li class="vendor-entry" id="{slug}" data-kind="{escape(kinds)}" data-category="{escape(topics)}" data-region="{escape(areas)}" data-region-label="{escape(geography)}">
            <div class="vendor-entry-main">
              <div class="vendor-identity">
                <div class="vendor-mark">{mark}</div>
                <div>
                  <h3>{name}</h3>
                  <dl class="vendor-meta">
                    <div><dt class="visually-hidden">Offering</dt><dd>{escape(entry["offering"])}</dd></div>
                    <div><dt class="visually-hidden">Listed locations</dt><dd>{escape(entry["locations"])}</dd></div>
                  </dl>
                </div>
              </div>
              <p class="vendor-desc">{escape(entry["description"])}</p>
              <p class="vendor-topics">{topic_tags}</p>
            </div>
            <div class="vendor-sources">
{sources}
            </div>
          </li>'''


def chips_html(vendors, categories, filter_labels):
    counts = {key: sum(key in vendor["categories"] for vendor in vendors) for key in categories}
    order = CHIP_ORDER + sorted(
        (key for key in categories if key not in CHIP_ORDER),
        key=lambda key: (-counts[key], key),
    )
    chips = [("", "All", len(vendors))] + [
        (key, filter_labels.get(key, categories[key]), counts[key])
        for key in order
        if counts[key]
    ]
    return "\n".join(
        f'        <button type="button" data-category="{escape(key)}" aria-pressed="{"true" if key == "" else "false"}">'
        f'{escape(label)} <span class="chip-count">{count}</span></button>'
        for key, label, count in chips
    )


def main():
    data = json.loads((ROOT / "data" / "vendors.json").read_text())
    categories = data["categories"]
    filter_labels = data.get("filterLabels", {})
    regions = data["regions"]
    vendors = sorted(data["vendors"], key=lambda entry: entry["name"].casefold())
    if len({entry["id"] for entry in vendors}) != len(vendors):
        raise ValueError("Vendor IDs must be unique")

    page = PAGE.read_text()
    page = replace_region(page, "vendor-categories", options({
        key: filter_labels.get(key, label) for key, label in categories.items()
    }))
    page = replace_region(page, "vendor-regions", options(regions))
    page = replace_region(page, "vendor-entries", "\n".join(
        entry_html(entry, categories, filter_labels, regions) for entry in vendors
    ))
    page = replace_region(page, "vendor-shortcuts", chips_html(vendors, categories, filter_labels))
    used = {key for entry in vendors for key in entry["categories"]}
    page = replace_region(page, "vendor-stats", (
        f"<strong>{len(vendors)}</strong> vendors · <strong>{len(used)}</strong> categories · "
        "alphabetical, not paid"
    ))
    page, count = re.subn(
        r'(<p id="vendor-count" role="status">).*?(</p>)',
        rf'\g<1>{len(vendors)} listings\g<2>', page,
    )
    if count != 1:
        raise ValueError("Expected one directory result count")
    PAGE.write_text(page)
    print(f"Built {len(vendors)} vendor listings.")


if __name__ == "__main__":
    main()
