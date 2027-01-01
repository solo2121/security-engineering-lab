"""Run the DevOps lab's health check against stand-in commands."""

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = "labs/infrastructure/devops-linux-lab/scripts/validate-lab.sh"

VAGRANT = r"""#!/bin/sh
if [ "$1" = status ]; then
  echo "1,control-1,state,running"
  echo "1,worker-1,state,running"
  exit 0
fi
echo "Startup banner"
echo __OUTPUT__
case "$4" in
  *"get nodes"*) printf 'control-1 Ready master 1d v1\nworker-1 %s none 1d v1\n' "$WORKER" ;;
  *"get pods"*) printf 'default web 1/1 Running 0 1d\nkube-system job 0/1 Completed 0 1d\n' ;;
  *"get node control-1"*) echo 192.168.121.10 ;;
  *"get svc"*) echo "harbor harbor NodePort 10.0.0.1 <none> 443:30001/TCP 1d" ;;
  *kube-bench*) echo "$BENCH" ;;
esac
"""


def _run(tmp_path, worker, bench="== Summary total =="):
    lab = tmp_path / "lab" / "scripts"
    lab.mkdir(parents=True)
    shutil.copy(ROOT / SCRIPT, lab / "validate-lab.sh")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fakes = {
        "vagrant": VAGRANT,
        "virsh": "#!/bin/sh\necho vagrant-libvirt\n",
        "curl": '#!/bin/sh\necho \'{"status":"healthy"}\'\n',
    }
    for name, body in fakes.items():
        (bin_dir / name).write_text(body)
        (bin_dir / name).chmod(0o755)
    return subprocess.run(
        ["bash", str(lab / "validate-lab.sh")],
        env={"PATH": f"{bin_dir}:{os.environ['PATH']}", "WORKER": worker, "BENCH": bench},
        capture_output=True,
        text=True,
    )


def test_every_section_runs_and_a_healthy_lab_passes(tmp_path):
    result = _run(tmp_path, "Ready")
    assert result.returncode == 0, result.stdout
    for text in ("control-1 is running", "2 of 2 ready", "all 2 healthy", "Harbor is healthy"):
        assert text in result.stdout
    assert "kube-bench completed" in result.stdout
    assert "Startup banner" not in result.stdout


def test_a_node_that_is_not_ready_fails(tmp_path):
    result = _run(tmp_path, "NotReady")
    assert result.returncode == 1
    assert "only 1 of 2 ready" in result.stdout
    assert "Harbor is healthy" in result.stdout


def test_a_kube_bench_error_is_not_reported_as_completed(tmp_path):
    result = _run(tmp_path, "Ready", 'The Job "kube-bench-node" is invalid')
    assert "kube-bench completed" not in result.stdout
    assert "kube-bench didn't finish" in result.stdout
