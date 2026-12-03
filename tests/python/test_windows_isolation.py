#!/usr/bin/env python3
"""Static checks that Windows guests stay off the internet after a reboot."""

from pathlib import Path

import pytest

AD = Path(__file__).resolve().parents[2] / "labs" / "security" / "active-directory"
LABS = ("base", "vlan-segmented")


@pytest.mark.parametrize("lab", LABS)
def test_gateway_removal_runs_on_every_boot(lab):
    text = (AD / lab / "vagrant" / "windows.rb").read_text(encoding="utf-8")
    body = text.split("def disable_internet_gateway", 1)[1].split("\nend", 1)[0]
    assert 'run: "always"' in body


@pytest.mark.parametrize("lab", LABS)
def test_dhcp_cannot_restore_the_default_route(lab):
    text = (AD / lab / "provision" / "windows" / "disable-internet-gateway.ps1").read_text(encoding="utf-8")
    assert "-IgnoreDefaultRoutes Enabled" in text
