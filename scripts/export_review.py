#!/usr/bin/env python3
"""Export the browser-only Cyber Connect review site."""

import argparse
from html import escape
from pathlib import Path
import re
from urllib.parse import urlsplit


PUBLIC = Path(__file__).resolve().parents[1] / "public"
REQUEST_PAGES = (
    "index.html",
    "services/penetration-testing/index.html",
    "services/identity-access-management/index.html",
    "services/iso-27001-readiness/index.html",
    "services/security-questionnaire-support/index.html",
    "providers/index.html",
)
ABOUT = "company/index.html"
PRIVACY = "privacy/index.html"
DIRECTORY = "vendors/index.html"
STATIC_ASSETS = (
    "app.js",
    "style.css",
    "station-wordmark-white.svg",
    "project-discussion.jpg",
    "fonts/instrument-sans.woff2",
    "fonts/instrument-sans-OFL.txt",
    "fonts/source-serif-4.woff2",
    "fonts/source-serif-4-OFL.txt",
)
CSP = "connect-src 'none'; form-action 'none'; object-src 'none'; base-uri 'none'"
REVIEW_CSS = """
.review-notice {
  margin-block: 0;
  padding-block: 6px;
  color: var(--muted);
  font-size: .875rem;
}
"""


def replace_one(source, pattern, replacement, description):
    """Fail before writing an export when an expected HTML element changes."""
    result, count = re.subn(pattern, replacement, source, flags=re.IGNORECASE | re.DOTALL)
    if count != 1:
        raise ValueError(f"Expected one {description}, found {count}.")
    return result


def element_with_attr(tag, attr, value):
    return rf"""<{tag}\b(?=[^>]*\s{re.escape(attr)}\s*=\s*["']{re.escape(value)}["'])[^>]*>"""


def remove_attributes(tag, names):
    attrs = "|".join(re.escape(name) for name in names)
    return re.sub(
        rf"""\s+(?:{attrs})(?=\s|=|/?>)(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?""",
        "",
        tag,
        flags=re.IGNORECASE,
    )


def request_preview(page):
    def convert_form(match):
        opening, contents = match.groups()
        application = "/api/provider-applications" in opening
        # A dialog-form submission outside a dialog takes no action. The CSP
        # also blocks network submissions if script or native behavior changes.
        opening = remove_attributes(opening, ("action", "method"))[:-1] + ' method="dialog">'
        contents = replace_one(
            contents,
            element_with_attr("p", "class", "preview-note") + r".*?</p>",
            '<p class="preview-note">This demo uses sample details. Nothing is sent or saved.</p>',
            "preview note",
        )
        contents = replace_one(
            contents,
            element_with_attr("input", "id", "email"),
            lambda m: remove_attributes(m[0], ("value", "autocomplete", "readonly")).rstrip("/> ")
            + ' value="review@example.com" readonly>',
            "email field",
        )
        def lock_sample_input(field):
            tag = remove_attributes(field[1], ("value", "readonly", "data-review-value"))
            return tag.rstrip("/> ") + f' value="{escape(field[2], quote=True)}" readonly>'

        contents = re.sub(
            r'(<input\b(?=[^>]*\bdata-review-value="([^"]*)")[^>]*>)',
            lock_sample_input,
            contents,
        )
        sample_brief = ("I designed access reviews for a software company and delivered an approval map and rollout plan."
                        if application else "We’d like to discuss a security project for next quarter.")
        contents = re.sub(
            element_with_attr("textarea", "id", "brief") + r".*?</textarea>",
            lambda m: remove_attributes(m[0].split(">", 1)[0], ("readonly",))
            + f" readonly>{sample_brief}</textarea>",
            contents,
            flags=re.IGNORECASE | re.DOTALL,
        )
        contents = replace_one(
            contents,
            "(" + element_with_attr("button", "type", "submit") + r").*?</button>",
            lambda m: m[1] + "Preview confirmation</button>",
            "proposal button",
        )
        contents = re.sub(
            r"<noscript\b[^>]*>.*?</noscript>",
            '<noscript><p class="field-help">Enable JavaScript to try the demo.</p></noscript>',
            contents,
            flags=re.IGNORECASE | re.DOTALL,
        )
        return opening + contents + "</form>"

    page = replace_one(
        page,
        "(" + element_with_attr("form", "id", "project-form") + r")(.*?)</form>",
        convert_form,
        "proposal form",
    )
    return replace_one(page, r"<body\b", '<body data-review-preview="true"', "body")


def privacy_preview(page):
    page = replace_one(
        page,
        element_with_attr("meta", "name", "description"),
        '<meta name="description" content="How the Cyber Connect review preview handles the proposal demo.">',
        "privacy description",
    )
    page = replace_one(
        page,
        r"<p>Use fictional details.*?</p>",
        "<p>The proposal demo uses sample contact details. Please leave out real business or personal information.</p>",
        "privacy introduction",
    )
    page = replace_one(
        page,
        r"<p>The preview writes.*?</p>\s*<p>The preview application.*?</p>",
        "<p>The demo runs in your browser. The preview has no proposal inbox. It does not send inquiries or save your choices.</p>\n"
        "      <p>The hosting provider may process technical request data needed to deliver this page.</p>",
        "preview data explanation",
    )
    return replace_one(
        page,
        r"<p>This preview uses no cookies or visitor analytics\.</p>",
        "<p>The preview website adds no cookies or analytics scripts.</p>",
        "preview cookies explanation",
    )


def build_page(name, page, origin):
    robots_meta = element_with_attr("meta", "name", "robots")
    page = re.sub(r"[ \t]*" + robots_meta + r"[ \t]*\r?\n?", "", page, flags=re.IGNORECASE)
    metadata = [
        '<meta name="robots" content="noindex">',
        f'<meta http-equiv="Content-Security-Policy" content="{CSP}">',
    ]
    if name == "index.html":
        metadata += [
            '<meta property="og:type" content="website">',
            f'<meta property="og:url" content="{escape(origin + "/", quote=True)}">',
            '<meta property="og:title" content="Cyber Connect by Station | Website Preview">',
            '<meta property="og:description" content="See how one cybersecurity brief can lead to comparable proposals from independent providers.">',
        ]
    page = replace_one(page, r"</head>", "  " + "\n  ".join(metadata) + "\n</head>", "head")
    if name in REQUEST_PAGES:
        page = request_preview(page)
        page = replace_one(
            page,
            r"</header>\s*(<main\b[^>]*>)",
            r'</header>\n\1\n  <p class="review-notice">Website preview for review</p>',
            "main content",
        )
    elif name == ABOUT:
        page = replace_one(
            page,
            r"<p>This site is a local preview\..*?</p>",
            "<p>This is a website preview for review. The operating entity’s registered details and contact information are pending.</p>",
            "business details note",
        )
    elif name == PRIVACY:
        page = privacy_preview(page)
    return page


def export_review(destination, origin):
    url = urlsplit(origin)
    if url.scheme != "https" or not url.hostname or url.username or url.password or url.path not in ("", "/") or url.query or url.fragment:
        raise ValueError("Provide the review site's HTTPS origin without a path.")
    if destination.is_symlink():
        raise ValueError("The export directory must not be a symlink.")
    destination = destination.resolve()
    if destination == PUBLIC or destination.is_relative_to(PUBLIC):
        raise ValueError("Export to a directory outside public.")

    files = {}
    for name in (*REQUEST_PAGES, ABOUT, PRIVACY, DIRECTORY):
        files[Path(name)] = build_page(name, (PUBLIC / name).read_text(encoding="utf-8"), origin.rstrip("/")).encode()
    for name in STATIC_ASSETS:
        files[Path(name)] = (PUBLIC / name).read_bytes()
    for logo in (PUBLIC / "vendors" / "logos").glob("*.png"):
        files[logo.relative_to(PUBLIC)] = logo.read_bytes()
    files[Path("style.css")] += REVIEW_CSS.encode()
    files[Path("robots.txt")] = b"User-agent: *\nDisallow: /\n"

    # Refuse stale files rather than uploading anything outside the allowlist.
    for path in destination.rglob("*"):
        if path.is_symlink() or (not path.is_dir() and path.relative_to(destination) not in files):
            raise ValueError(f"Unexpected existing path in the export: {path}")
    for relative, contents in files.items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(contents)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="Static review output directory")
    parser.add_argument("--origin", required=True, help="Public HTTPS origin of the review site")
    args = parser.parse_args()
    try:
        export_review(args.destination, args.origin)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not export Cyber Connect: {error}\n")
    print(f"Review site exported to {args.destination.resolve()}")


if __name__ == "__main__":
    main()
