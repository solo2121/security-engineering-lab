# =============================================================================
# Makefile — security-engineering-lab developer convenience wrapper
# =============================================================================
# These targets wrap the existing tooling documented in CONTRIBUTING.md and
# used in .github/workflows/ci.yml. They do not change project behavior —
# each target simply runs the same commands a contributor would run by hand.
#
# Requires: pip install -r requirements-dev.txt
# =============================================================================

.PHONY: help lint test validate validate-virtualbox validate-repo security docs docs-refs coverage prereq format typecheck box-check own-urls

help:
	@echo "Available targets:"
	@echo "  make lint               - shellcheck (warnings+) + flake8 (informational)"
	@echo "  make format             - ruff check + black --check (blocks in CI)"
	@echo "  make typecheck          - mypy on tools/lib (blocks in CI)"
	@echo "  make test               - run pytest and bats unit test suites"
	@echo "  make coverage           - run pytest with coverage report"
	@echo "  make validate           - vagrant validate on all three lab Vagrantfiles (KVM/libvirt)"
	@echo "  make validate-virtualbox - vagrant validate on all three VirtualBox Vagrantfiles"
	@echo "  make validate-repo      - repository structure/docs/Vagrantfile health check (scripts/validate_lab.py)"
	@echo "  make security      - bandit (informational) + detect-secrets scan"
	@echo "  make docs          - markdown link check across the repo"
	@echo "  make docs-refs     - catch dangling filenames in doc index bullets/tables (scripts/check_doc_references.py)"
	@echo "  make prereq        - run scripts/check-prerequisites.sh"
	@echo "  make box-check     - check every Vagrant box in scripts/box_manifest.json is still published (network)"
	@echo "  make own-urls      - check links to this repo's own releases resolve (network)"

lint:
	@echo "==> shellcheck (warnings and errors)"
	@find . -name "*.sh" -not -path "./.git/*" -print0 | \
		xargs -0 -n1 shellcheck --severity=warning \
		--exclude=SC1091,SC2034,SC2155,SC2207
	@echo "==> flake8 (informational)"
	@flake8 --max-line-length=120 \
		--extend-ignore=E501,W503,E302,E303,W291,W293,E711,E712,E128,W292,F401,E722,F811,E305 \
		--exclude=.git,__pycache__ $$(find . -name "*.py" -not -path "./.git/*") || true

format:
	@echo "==> ruff check"
	@ruff check .
	@echo "==> black --check (run 'black .' to fix)"
	@black --check .

typecheck:
	@echo "==> mypy (tools/lib)"
	@mypy tools/lib

test:
	@echo "==> pytest"
	pytest tests/python/ -v
	@echo "==> pytest (windows-hardening advanced controls, static checks)"
	pytest tests/test_windows_hardening_advanced.py -v
	@echo "==> bats"
	bats tests/bash/

coverage:
	@echo "==> pytest with coverage (product code only; floor in pyproject.toml, matches CI)"
	pytest tests/python/ -v --cov --cov-report=term-missing

validate:
	@echo "==> vagrant validate (active-directory/base)"
	cd labs/security/active-directory/base && vagrant validate
	@echo "==> vagrant validate (active-directory/vlan-segmented)"
	cd labs/security/active-directory/vlan-segmented && vagrant validate
	@echo "==> vagrant validate (devops-linux-lab)"
	cd labs/infrastructure/devops-linux-lab && vagrant validate

validate-virtualbox:
	@echo "==> vagrant validate (active-directory/base, VirtualBox)"
	cd labs/security/active-directory/base && VAGRANT_DEFAULT_PROVIDER=virtualbox vagrant validate
	@echo "==> vagrant validate (active-directory/vlan-segmented, VirtualBox)"
	cd labs/security/active-directory/vlan-segmented && VAGRANT_DEFAULT_PROVIDER=virtualbox vagrant validate
	@echo "==> vagrant validate (devops-linux-lab, VirtualBox)"
	cd labs/infrastructure/devops-linux-lab && VAGRANT_DEFAULT_PROVIDER=virtualbox vagrant validate

validate-repo:
	@echo "==> repository health validation (scripts/validate_lab.py)"
	python3 scripts/validate_lab.py

security:
	@echo "==> bandit (informational only — see SECURITY.md for intentional findings)"
	@bandit --recursive --severity-level medium --confidence-level medium \
		--exclude ./.git --format txt $$(find . -name "*.py" -not -path "./.git/*") || true
	@echo "==> detect-secrets scan"
	detect-secrets scan --baseline .secrets.baseline

docs:
	@echo "==> markdown-link-check (informational only)"
	@find . -name "*.md" -not -path "./.git/*" -print0 | \
		xargs -0 -n1 -I{} markdown-link-check --config .markdown-link-check.json {} || true

docs-refs:
	@echo "==> doc reference check (blocks — catches dangling filenames markdown-link-check can't see)"
	python3 scripts/check_doc_references.py

prereq:
	./scripts/check-prerequisites.sh

box-check:
	@python3 scripts/check_box_availability.py

own-urls:
	@python3 scripts/check_own_urls.py
