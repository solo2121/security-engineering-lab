"""The DevOps setup scripts must not install Harbor without a real password."""

import subprocess
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parents[2] / "labs/infrastructure/devops-linux-lab"
SCRIPTS = ["provision/master/01-base-k3s-harbor.sh", "provision/cicd/cicd-tools.sh"]


def guard(script: str) -> str:
    """Return the password check from a provisioning script."""
    lines = (LAB / script).read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if 'if [ -z "$HARBOR_PASS" ]' in line)
    end = next(i for i in range(start, len(lines)) if lines[i].strip() == "fi")
    return "\n".join(lines[start : end + 1])


@pytest.mark.parametrize("script", SCRIPTS)
@pytest.mark.parametrize(
    ("password", "code"),
    [("", 1), ("PLACEHOLDER_FOR_PARSING", 1), ("a-real-password", 0)],
)
def test_password_check(script, password, code):
    result = subprocess.run(
        ["bash", "-euo", "pipefail", "-c", guard(script)],
        env={"HARBOR_PASS": password, "PATH": "/usr/bin:/bin"},
        capture_output=True,
        text=True,
    )
    assert result.returncode == code
