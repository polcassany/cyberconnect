# Cyber Connect

A first version of the cybersecurity project intake site. Requests are saved in a local SQLite inbox so Cyber Connect can review them, scope a proposal, and source specialists to lead delivery under its client agreement.

## Run locally

Requires Python 3. Run `python3 server.py` and open [the local site](http://127.0.0.1:8000).

Run `python3 server.py --inbox` to see submissions, newest first. The database is stored at `data/inbox.sqlite3`. Set `CYBER_CONNECT_DB` to use a different file.

This preview runs on loopback. Before accepting requests from external visitors, deploy the site with a private, persistent inbox. Email notifications are not configured in this version.

See [launch preparation](LAUNCH.md) for the business details, privacy notice, and delivery terms needed before public launch.

## Vendor directory

The directory at `/vendors/` lists vendors and links to the site's buying guides. Edit records in `data/vendors.json`, using vendor sources to check the offering and locations. Add a locally stored PNG mark in `public/vendors/logos/` named for the vendor ID, or use the record's `logo` field for a shared mark. Run `python3 scripts/build_vendor_directory.py` to refresh the static page. Regional filters describe listed locations. Confirm coverage, availability, and delivery terms with the vendor. Listings are alphabetical and editorial inclusion is independent of payment.
