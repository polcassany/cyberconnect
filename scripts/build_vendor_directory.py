#!/usr/bin/env python3
"""Refresh the static vendor entries from data/vendors.json."""

from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "public" / "vendors" / "index.html"
LOGOS = PAGE.parent / "logos"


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


def entry_html(entry, categories, regions):
    slug = entry["id"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"Invalid vendor ID: {slug}")
    name = escape(entry["name"])
    labels = " · ".join(categories[key] for key in entry["categories"])
    geography = ", ".join(regions[key] for key in entry["regions"])
    kinds = " ".join(entry["kinds"])
    topics = " ".join(entry["categories"])
    areas = " ".join(entry["regions"])

    logo = LOGOS / f'{entry.get("logo", slug)}.png'
    if logo.is_file():
        mark = (
            f'<img src="/vendors/logos/{escape(logo.name)}" alt="" width="34" height="34" '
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
                <h3>{name}</h3>
              </div>
              <p>{escape(entry["description"])}</p>
              <p class="vendor-topics">{escape(labels)}</p>
            </div>
            <dl class="vendor-meta">
              <div><dt>Offering</dt><dd>{escape(entry["offering"])}</dd></div>
              <div><dt>Listed locations</dt><dd>{escape(entry["locations"])}</dd></div>
            </dl>
            <div class="vendor-sources">
{sources}
            </div>
          </li>'''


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
        entry_html(entry, categories, regions) for entry in vendors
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
