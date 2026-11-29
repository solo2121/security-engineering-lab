#!/usr/bin/env python3
"""Unit tests for scripts/check_own_urls.py."""

import importlib.util
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "scripts" / "check_own_urls.py"


def _load():
    spec = importlib.util.spec_from_file_location("check_own_urls", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["check_own_urls"] = module
    spec.loader.exec_module(module)
    return module


cou = _load()
BASE = "https://github.com/solo2121/security-engineering-lab/releases"


def test_finds_release_urls_and_ignores_others(tmp_path):
    (tmp_path / "a.md").write_text(
        f"[v]({BASE}/download/media-v1/dc01.webm) and [t]({BASE}/tag/v1.1).\n"
        "[other](https://github.com/someone/else/releases/download/x/y.zip)\n"
        f"[plain]({BASE}) is not checked\n"
    )
    urls = cou.find_urls(tmp_path)
    assert set(urls) == {f"{BASE}/download/media-v1/dc01.webm", f"{BASE}/tag/v1.1"}


def test_skips_git_directory(tmp_path):
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "x.md").write_text(f"{BASE}/tag/v9")
    assert cou.find_urls(tmp_path) == {}


def test_main_fails_on_404_only(tmp_path, capsys):
    (tmp_path / "a.md").write_text(f"{BASE}/download/media-v1/dc01.webm")
    assert cou.main(tmp_path, check=lambda u: 404) == 1
    assert cou.main(tmp_path, check=lambda u: 200) == 0
    assert cou.main(tmp_path, check=lambda u: None) == 0
    assert "UNKNOWN" in capsys.readouterr().out


def test_repo_docs_contain_no_syntax_surprises():
    # Real docs must be scannable without error.
    cou.find_urls(PROJECT_ROOT)


def test_status_of_maps_responses(monkeypatch):
    import io
    import urllib.error

    class Resp:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    monkeypatch.setattr(cou.time, "sleep", lambda s: None)
    monkeypatch.setattr(cou.urllib.request, "urlopen", lambda *a, **k: Resp())
    assert cou.status_of("https://x") == 200

    def raise404(*a, **k):
        raise urllib.error.HTTPError("u", 404, "nf", {}, io.BytesIO())

    monkeypatch.setattr(cou.urllib.request, "urlopen", raise404)
    assert cou.status_of("https://x") == 404

    def down(*a, **k):
        raise urllib.error.URLError("down")

    monkeypatch.setattr(cou.urllib.request, "urlopen", down)
    assert cou.status_of("https://x") is None


def test_latest_download_links_are_checked(tmp_path):
    (tmp_path / "a.md").write_text(f"[x]({BASE}/latest/download/devops1.webm)")
    assert set(cou.find_urls(tmp_path)) == {f"{BASE}/latest/download/devops1.webm"}
