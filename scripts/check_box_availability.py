#!/usr/bin/env python3
"""Check that every Vagrant box the labs use is still published.

Reads scripts/box_manifest.json and asks Vagrant Cloud (or, for direct
downloads, the download server) whether each box still exists for the
providers the labs need. It catches the kind of drift that breaks
`vagrant up` for everyone at once: a box that was deleted, a version that was
yanked, a provider build that was never published.

Exit codes: 0 all good (warnings are possible), 1 a required box or provider
is missing, 2 the manifest could not be read. A network error is reported as a
warning, not a failure, unless --strict is given or every single lookup failed
(then the check itself is broken and the run fails).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable

API = "https://app.vagrantup.com/api/v2/box/"
MANIFEST = Path(__file__).resolve().parent / "box_manifest.json"
USER_AGENT = "security-engineering-lab-box-check"

OK, MISSING, UNKNOWN = "ok", "missing", "unknown"


class NotFound(Exception):
    """The server answered 404/410."""


def _open(url: str, method: str = "GET", retries: int = 3, timeout: int = 30) -> bytes:
    """Fetch a URL; retry network errors, raise NotFound on 404/410."""
    last: Exception | None = None
    for attempt in range(retries):
        request = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
                return response.read() if method == "GET" else b""
        except urllib.error.HTTPError as exc:
            if exc.code in (404, 410):
                raise NotFound(url) from exc
            last = exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = exc
        time.sleep(2 * (attempt + 1))
    raise OSError(f"{url}: {last}")


def fetch_box(name: str) -> dict:
    return json.loads(_open(API + name))


def fetch_catalog(url: str) -> dict:
    """A box catalog a project hosts itself, in Vagrant's metadata format."""
    try:
        return json.loads(_open(url))
    except ValueError as exc:
        raise OSError(f"{url}: not a box catalog ({exc})") from exc


def head(url: str) -> None:
    _open(url, method="HEAD")


def _published(box: dict) -> list[dict]:
    """Versions that can still be downloaded (revoked or unreleased ones cannot)."""
    return [v for v in box.get("versions", []) if v.get("status", "active") == "active"]


def providers_for(box: dict, version: str | None) -> set[str] | None:
    """Provider names of the pinned version. None if that version is gone.

    Without a pin Vagrant picks the newest version that has the provider it
    was asked for, so every published version counts, not only the newest one.
    """
    if version:
        for item in _published(box):
            if item.get("version") == version:
                return {p["name"] for p in item.get("providers", [])}
        return None
    found: set[str] = set()
    for item in _published(box) or [box.get("current_version") or {}]:
        found |= {p["name"] for p in item.get("providers", [])}
    return found


def check_box(entry: dict, fetch: Callable[[str], dict] = fetch_box) -> tuple[str, str]:
    name = entry["name"]
    try:
        box = fetch_catalog(entry["catalog"]) if "catalog" in entry else fetch(name)
    except NotFound:
        if entry.get("optional"):
            return OK, f"{name}: best-effort box no longer exists on Vagrant Cloud (not required)"
        return MISSING, f"{name}: the box no longer exists on Vagrant Cloud"
    except OSError as exc:
        return UNKNOWN, f"{name}: could not reach Vagrant Cloud ({exc})"
    version = entry.get("version")
    found = providers_for(box, version)
    if found is None:
        offered = [v["version"] for v in _published(box)][:3]
        hint = f"; newest published: {', '.join(offered)}" if offered else ""
        return MISSING, f"{name}: pinned version {version} is no longer published{hint}"
    missing = sorted(set(entry.get("providers", [])) - found)
    if missing:
        return (
            MISSING,
            f"{name}: no {', '.join(missing)} build in any published version (has: {', '.join(sorted(found)) or 'none'})",
        )
    note = ""
    optional = sorted(set(entry.get("optional_providers", [])) - found)
    if optional:
        note = f" (best-effort provider not published: {', '.join(optional)})"
    return OK, f"{name}{' ' + version if version else ''}: {', '.join(sorted(found))}{note}"


def check_url(entry: dict, probe: Callable[[str], None] = head) -> tuple[str, str]:
    try:
        probe(entry["url"])
    except NotFound:
        return MISSING, f"{entry['name']}: download URL returns 404"
    except OSError as exc:
        return UNKNOWN, f"{entry['name']}: could not reach the download server ({exc})"
    return OK, f"{entry['name']}: download URL is reachable"


def run(manifest: dict, fetch=None, probe=None) -> list[tuple[str, str]]:
    fetch = fetch or fetch_box
    probe = probe or head
    results = [check_box(entry, fetch) for entry in manifest.get("boxes", [])]
    results += [check_url(entry, probe) for entry in manifest.get("urls", [])]
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--strict", action="store_true", help="treat network errors as failures")
    args = parser.parse_args(argv)
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"Cannot read {args.manifest}: {exc}", file=sys.stderr)
        return 2

    results = run(manifest)
    labels = {OK: "OK     ", MISSING: "MISSING", UNKNOWN: "UNKNOWN"}
    for status, detail in results:
        print(f"{labels[status]} {detail}")
    missing = [d for s, d in results if s == MISSING]
    unknown = [d for s, d in results if s == UNKNOWN]
    print(f"\n{len(results) - len(missing) - len(unknown)} ok, {len(missing)} missing, {len(unknown)} unknown")
    if missing or (args.strict and unknown):
        return 1
    if results and len(unknown) == len(results):
        # Every lookup failed: the check itself is not working, so do not report a pass.
        print("Every lookup failed; treating the run as a failure.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
