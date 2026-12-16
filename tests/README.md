# Tests

Automated test suites for the security-engineering-lab. These run in CI via
the `run-tests` job in `.github/workflows/ci.yml`, and can also be run
locally before committing.

## Layout

```
tests/
├── python/                              # pytest unit tests for Python tooling, repository checks and lab layout
├── bash/                                # bats unit tests for Bash scripts
└── test_windows_hardening_advanced.py   # static checks for the windows-hardening advanced controls
```

The LLM lab has its own suite in
[`labs/security/active-directory/base/llm-lab/tests/`](../labs/security/active-directory/base/llm-lab/tests/),
which CI runs separately.

### What the Python test files cover

| Files in `tests/python/` | What they protect |
|---|---|
| `test_lib_banner_and_logging.py`, `test_lib_cli.py`, `test_lib_subprocess.py`, `test_lib_validators.py` | The shared `tools/lib` modules (CLI scaffolding, logging, banners, subprocess, validators) |
| `test_port_scanner.py`, `test_tcpdump_wrapper.py`, `test_exploit_guard.py` | The pure logic of the security tools and the exploit script's authorization guard |
| `test_validate_lab.py`, `test_check_doc_references.py` | The repository health check and the dangling-reference checker |
| `test_check_box_availability.py` | The Vagrant box availability check, and that `scripts/box_manifest.json` matches the boxes the labs really use |
| `test_check_own_urls.py` | The check for dead links to this repository's own releases |
| `test_base_lab_vagrant_layout.py`, `test_devops_lab_vagrant_layout.py`, `test_vlan_lab_vagrant_layout.py`, `test_hardening_lab_vagrant_layout.py` | That each lab's Vagrantfile loads every file under its `vagrant/` directory, in a valid order |
| `test_lab_diagrams.py` | That the AD base, VLAN and DevOps topology SVGs match the generator, the Vagrant files and the README |
| `test_architecture_diagram.py` | That the two architecture SVGs match their generator and the labs' VM and profile counts |
| `test_windows_isolation.py` | That Windows guests in the AD labs stay off the internet after a reboot |
| `test_detection_map.py` | That every link in the attack guides' Detection Map resolves |

## Running the Python tests

```bash
pip install -r requirements-dev.txt
pytest tests/python/ -v
pytest tests/test_windows_hardening_advanced.py -v

# With coverage (product code only; the scope and floor are set in pyproject.toml)
make coverage
```

## Running the Bash tests

Requires [bats-core](https://github.com/bats-core/bats-core):

```bash
sudo apt-get install -y bats   # Debian/Ubuntu
bats tests/bash/
```

## What's covered

These suites intentionally test the **pure logic** in each script — argument
parsing, data structures, configuration tables, and output formatting —
rather than the parts that require root privileges, real network access,
or a live libvirt/Vagrant environment. End-to-end validation of the labs
themselves is handled by `validate-lab.sh` and the lab-specific
`test-*.sh` scripts, which are meant to be run inside a provisioned VM.

## Adding new tests

- For a new Python script: add `tests/python/test_<script_name>.py`.
  If the source file has a hyphen in its name (e.g. `port-scanner.py`),
  load it with `importlib.util.spec_from_file_location` instead of a
  normal `import`, since hyphens aren't valid in Python identifiers.
- For a new Bash script: add `tests/bash/test_<script_name>.bats`.
  Make sure the script guards its `main` call with
  `if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then main "$@"; fi` so it can
  be safely `source`d by the test file without actually executing.
