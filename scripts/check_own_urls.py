#!/usr/bin/env python3
"""Fail when the docs link to a release or release asset of this repo that does not exist.

Covers `releases/download/<tag>/<file>`, `releases/latest/download/<file>` and
`releases/tag/<tag>` links.

The general markdown link check only reports, because third-party links rot for
reasons that are not ours. Links to our own releases are different: if the
README promises a recording and the release was never published, that is a real
bug. This check looks only at those links.

Exit codes: 0 all links resolve (or could not be checked), 1 a link returns
404/410.
"""

from __future__ import annotations

import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = "solo2121/security-engineering-lab"
PATTERN = re.compile(
    r"https://github\.com/" + re.escape(REPO) + r"/releases/(?:latest/download|download|tag)/[^\s)>\"'`]+"
)
SKIP_DIRS = {".git", "node_modules", ".venv", "venv"}
USER_AGENT = "security-engineering-lab-link-check"


def find_urls(root: Path) -> dict[str, list[str]]:
    """Map each release URL to the markdown files that contain it."""
    found: dict[str, list[str]] = {}
    for path in sorted(root.rglob("*.md")):
        if SKIP_DIRS & set(path.relative_to(root).parts):
            continue
        for url in PATTERN.findall(path.read_text(encoding="utf-8", errors="replace")):
            found.setdefault(url.rstrip(".,;"), []).append(str(path.relative_to(root)))
    return found


def status_of(url: str, retries: int = 3) -> int | None:
    """HTTP status after redirects, or None if the server could not be reached."""
    for attempt in range(retries):
        request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
                return response.status
        except urllib.error.HTTPError as exc:
            if exc.code in (404, 410):
                return exc.code
        except (urllib.error.URLError, TimeoutError, OSError):
            pass
        time.sleep(2 * (attempt + 1))
    return None


def main(root: Path | None = None, check=status_of) -> int:
    root = root or Path(__file__).resolve().parent.parent
    urls = find_urls(root)
    broken = []
    for url, files in sorted(urls.items()):
        code = check(url)
        if code in (404, 410):
            broken.append((url, files))
            print(f"BROKEN  {url}  (in {', '.join(sorted(set(files)))})")
        elif code is None:
            print(f"UNKNOWN {url}  (could not reach github.com)")
        else:
            print(f"OK      {url}")
    print(f"\n{len(urls)} release link(s), {len(broken)} broken")
    if broken:
        print("Publish the release (or fix the link) before merging.", file=sys.stderr)
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
