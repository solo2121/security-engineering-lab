#!/usr/bin/env python3
"""Unit tests for scripts/check_box_availability.py and its manifest."""

import importlib.util
import io
import json
import re
import sys
import urllib.error
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "scripts" / "check_box_availability.py"
MANIFEST = PROJECT_ROOT / "scripts" / "box_manifest.json"


def _load():
    spec = importlib.util.spec_from_file_location("check_box_availability", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["check_box_availability"] = module
    spec.loader.exec_module(module)
    return module


cba = _load()


def _box(*providers, version="1.0", extra_versions=()):
    return {
        "current_version": {"version": version, "providers": [{"name": p} for p in providers]},
        "versions": [{"version": version, "providers": [{"name": p} for p in providers]}, *extra_versions],
    }


def test_ok_when_all_required_providers_exist():
    entry = {"name": "a/b", "providers": ["libvirt", "virtualbox"]}
    status, _ = cba.check_box(entry, lambda n: _box("libvirt", "virtualbox"))
    assert status == cba.OK


def test_missing_provider_is_reported():
    entry = {"name": "a/b", "providers": ["libvirt", "virtualbox"]}
    status, detail = cba.check_box(entry, lambda n: _box("virtualbox"))
    assert status == cba.MISSING
    assert "libvirt" in detail


def test_deleted_box_is_missing():
    def gone(name):
        raise cba.NotFound(name)

    status, _ = cba.check_box({"name": "a/b", "providers": ["libvirt"]}, gone)
    assert status == cba.MISSING


def test_network_error_is_unknown_not_missing():
    def down(name):
        raise OSError("boom")

    status, _ = cba.check_box({"name": "a/b", "providers": ["libvirt"]}, down)
    assert status == cba.UNKNOWN


def test_pinned_version_is_checked_not_the_current_one():
    old = {"version": "0.1.0", "providers": [{"name": "virtualbox"}]}
    box = _box("libvirt", version="2.0", extra_versions=[old])
    ok, _ = cba.check_box({"name": "a/b", "version": "0.1.0", "providers": ["virtualbox"]}, lambda n: box)
    assert ok == cba.OK
    gone, detail = cba.check_box({"name": "a/b", "version": "9.9", "providers": ["virtualbox"]}, lambda n: box)
    assert gone == cba.MISSING and "9.9" in detail


def test_optional_box_may_be_gone():
    def gone(name):
        raise cba.NotFound(name)

    assert cba.check_box({"name": "a/b", "providers": ["virtualbox"], "optional": True}, gone)[0] == cba.OK
    assert cba.check_box({"name": "a/b", "providers": ["virtualbox"]}, gone)[0] == cba.MISSING


def test_unpinned_box_counts_older_versions_with_the_provider():
    # Vagrant installs the newest version that has the requested provider.
    older = {"version": "0.9", "providers": [{"name": "libvirt"}]}
    box = _box("virtualbox", version="2.0", extra_versions=[older])
    status, _ = cba.check_box({"name": "a/b", "providers": ["libvirt", "virtualbox"]}, lambda n: box)
    assert status == cba.OK


def test_revoked_versions_do_not_count():
    revoked = {"version": "0.9", "status": "revoked", "providers": [{"name": "libvirt"}]}
    box = _box("virtualbox", version="2.0", extra_versions=[revoked])
    status, _ = cba.check_box({"name": "a/b", "providers": ["libvirt"]}, lambda n: box)
    assert status == cba.MISSING
    status, _ = cba.check_box({"name": "a/b", "version": "0.9", "providers": ["libvirt"]}, lambda n: box)
    assert status == cba.MISSING


def test_gone_pin_lists_the_newest_published_versions():
    box = _box("virtualbox", version="2.0", extra_versions=[{"version": "1.5", "providers": []}])
    _, detail = cba.check_box({"name": "a/b", "version": "9.9", "providers": ["virtualbox"]}, lambda n: box)
    assert "newest published: 2.0, 1.5" in detail


def test_optional_provider_does_not_fail():
    entry = {"name": "a/b", "providers": ["virtualbox"], "optional_providers": ["libvirt"]}
    status, detail = cba.check_box(entry, lambda n: _box("virtualbox"))
    assert status == cba.OK and "best-effort" in detail


def test_url_probe_results():
    entry = {"name": "x", "url": "https://example.invalid/x.box"}

    def gone(url):
        raise cba.NotFound(url)

    def down(url):
        raise OSError("down")

    assert cba.check_url(entry, lambda u: None)[0] == cba.OK
    assert cba.check_url(entry, gone)[0] == cba.MISSING
    assert cba.check_url(entry, down)[0] == cba.UNKNOWN


def test_main_exit_codes(tmp_path, monkeypatch):
    manifest = tmp_path / "m.json"
    manifest.write_text(json.dumps({"boxes": [{"name": "a/b", "providers": ["libvirt"]}], "urls": []}))
    monkeypatch.setattr(cba, "fetch_box", lambda n: _box("libvirt"))
    assert cba.main(["--manifest", str(manifest)]) == 0
    monkeypatch.setattr(cba, "fetch_box", lambda n: _box("virtualbox"))
    assert cba.main(["--manifest", str(manifest)]) == 1
    assert cba.main(["--manifest", str(tmp_path / "nope.json")]) == 2


def test_strict_turns_network_errors_into_failures(tmp_path, monkeypatch):
    manifest = tmp_path / "m.json"
    manifest.write_text(
        json.dumps({"boxes": [{"name": "a/b", "providers": ["libvirt"]}, {"name": "c/d", "providers": ["libvirt"]}]})
    )

    def flaky(name):
        if name == "a/b":
            raise OSError("down")
        return _box("libvirt")

    monkeypatch.setattr(cba, "fetch_box", flaky)
    assert cba.main(["--manifest", str(manifest)]) == 0
    assert cba.main(["--manifest", str(manifest), "--strict"]) == 1


# --- the manifest must match what the labs really download -------------------


def _lab_ruby_text():
    files = list((PROJECT_ROOT / "labs").rglob("*.rb")) + list((PROJECT_ROOT / "labs").rglob("Vagrantfile"))
    return "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in files)


def test_every_manifest_box_is_used_by_a_lab():
    text = _lab_ruby_text()
    for entry in json.loads(MANIFEST.read_text())["boxes"]:
        assert entry["name"] in text, f"{entry['name']} is in the manifest but no lab uses it"


def test_every_box_literal_in_the_labs_is_in_the_manifest():
    text = _lab_ruby_text()
    names = {e["name"] for e in json.loads(MANIFEST.read_text())["boxes"]}
    pattern = re.compile(
        r"""(?:\bbox\s*[:=]\s*|BOX\s*=\s*ENV\[[^\]]+\]\s*\|\|\s*|ENV\.fetch\('[A-Z_]*BOX',\s*|own_box\('[a-z0-9-]+',\s*)["']([a-z0-9_.-]+/[a-z0-9_.-]+)["']"""
    )
    found = set(pattern.findall(text))
    assert found, "box pattern matched nothing; the test is broken"
    assert found <= names, f"boxes used by labs but missing from the manifest: {sorted(found - names)}"


def test_rocky_urls_in_manifest_match_the_lab():
    text = (PROJECT_ROOT / "labs/infrastructure/devops-linux-lab/vagrant/settings.rb").read_text()
    urls = [e for e in json.loads(MANIFEST.read_text())["urls"] if "rockylinux.org" in e["url"]]
    assert urls
    for entry in urls:
        filename = entry["url"].rsplit("/", 1)[1]
        assert filename in text, f"{filename} is not referenced by the devops lab settings"


def test_own_box_urls_in_manifest_match_the_catalogs():
    listed = {e["url"] for e in json.loads(MANIFEST.read_text())["urls"] if "/releases/download/boxes-v" in e["url"]}
    published = {
        provider["url"]
        for path in (PROJECT_ROOT / "boxes").glob("*.json")
        for version in json.loads(path.read_text())["versions"]
        for provider in version["providers"]
    }
    assert listed == published


# --- HTTP layer ----------------------------------------------------------------


class _Resp:
    def __init__(self, body=b"{}", status=200):
        self._body, self.status = body, status

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_open_returns_body(monkeypatch):
    monkeypatch.setattr(cba.urllib.request, "urlopen", lambda *a, **k: _Resp(b'{"a": 1}'))
    assert cba.fetch_box("a/b") == {"a": 1}


def test_open_404_raises_notfound(monkeypatch):
    def raise404(*a, **k):
        raise urllib.error.HTTPError("u", 404, "nf", {}, io.BytesIO())

    monkeypatch.setattr(cba.urllib.request, "urlopen", raise404)
    try:
        cba.fetch_box("a/b")
    except cba.NotFound:
        return
    raise AssertionError("NotFound expected")


def test_open_retries_then_raises_oserror(monkeypatch):
    calls = []

    def boom(*a, **k):
        calls.append(1)
        raise urllib.error.URLError("down")

    monkeypatch.setattr(cba.urllib.request, "urlopen", boom)
    monkeypatch.setattr(cba.time, "sleep", lambda s: None)
    try:
        cba.head("https://example.invalid/x")
    except OSError:
        assert len(calls) == 3
        return
    raise AssertionError("OSError expected")


def test_all_lookups_failing_is_a_failure(tmp_path, monkeypatch):
    manifest = tmp_path / "m.json"
    manifest.write_text(
        json.dumps({"boxes": [{"name": "a/b", "providers": ["libvirt"]}, {"name": "c/d", "providers": ["libvirt"]}]})
    )

    def down(name):
        raise OSError("down")

    monkeypatch.setattr(cba, "fetch_box", down)
    assert cba.main(["--manifest", str(manifest)]) == 1


def test_some_lookups_failing_only_warns(tmp_path, monkeypatch):
    manifest = tmp_path / "m.json"
    manifest.write_text(
        json.dumps({"boxes": [{"name": "a/b", "providers": ["libvirt"]}, {"name": "c/d", "providers": ["libvirt"]}]})
    )

    def flaky(name):
        if name == "a/b":
            raise OSError("down")
        return _box("libvirt")

    monkeypatch.setattr(cba, "fetch_box", flaky)
    assert cba.main(["--manifest", str(manifest)]) == 0


def test_a_box_with_its_own_catalog_is_not_looked_up_on_vagrant_cloud(monkeypatch):
    seen = []
    monkeypatch.setattr(cba, "fetch_catalog", lambda url: seen.append(url) or _box("virtualbox"))
    entry = {"name": "a/b", "catalog": "https://example.org/a/b", "providers": ["virtualbox"]}

    def cloud(name):
        raise AssertionError("asked Vagrant Cloud")

    status, _ = cba.check_box(entry, cloud)
    assert status == cba.OK
    assert seen == ["https://example.org/a/b"]
