#!/usr/bin/env bash
#
# DevOps Lab Validation Script
# Run on your host. The Kubernetes checks run on control-1 through "vagrant ssh".
#
# A health check should report every problem, so there is no "set -e".
set -uo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

PASSED=0
FAILED=0
WARNED=0

log_pass() { echo -e "${GREEN}✓${NC} $1"; PASSED=$((PASSED + 1)); }
log_fail() { echo -e "${RED}✗${NC} $1"; FAILED=$((FAILED + 1)); }
log_warn() { echo -e "${YELLOW}⚠${NC} $1"; WARNED=$((WARNED + 1)); }
log_info() { echo -e "${BLUE}ℹ${NC} $1"; }
header() { echo -e "\n${BLUE}== $1 ==${NC}"; }

# Run a command on control-1. Only what it prints is returned, without the
# Vagrantfile's startup banner.
on_master() {
    # Without a terminal on stdin, ssh leaves your terminal's line endings alone.
    vagrant ssh control-1 -c "echo __OUTPUT__; $1" </dev/null 2>/dev/null |
        tr -d '\r' | sed '1,/^__OUTPUT__$/d'
}

kc() { on_master "sudo k3s kubectl $1"; }

check_system_requirements() {
    header "HOST"

    local mem cores disk
    mem=$(free -m | awk '/^Mem:/ {print int(($2 + 512) / 1024)}')
    if [ "$mem" -ge 16 ]; then
        log_pass "RAM: ${mem} GB"
    else
        log_warn "RAM: ${mem} GB (16 GB or more recommended)"
    fi

    cores=$(nproc)
    if [ "$cores" -ge 4 ]; then
        log_pass "CPU: ${cores} cores"
    else
        log_warn "CPU: ${cores} cores (4 or more recommended)"
    fi

    disk=$(df -BG --output=avail . | tail -1 | tr -dc '0-9')
    if [ "${disk:-0}" -ge 50 ]; then
        log_pass "Disk: ${disk} GB free"
    else
        log_warn "Disk: ${disk:-0} GB free (the VMs may run out of space)"
    fi

    if command -v virsh >/dev/null 2>&1; then
        if grep -qx vagrant-libvirt <<<"$(virsh -c qemu:///system net-list --name 2>/dev/null)"; then
            log_pass "Libvirt network vagrant-libvirt is active"
        else
            log_warn "Libvirt network vagrant-libvirt isn't active or can't be read"
        fi
    fi
}

check_vagrant() {
    header "VIRTUAL MACHINES"

    local states vm state
    states=$(vagrant status --machine-readable 2>/dev/null |
        awk -F, '$3 == "state" {print $2, $4}')

    if [ -z "$states" ]; then
        log_fail "vagrant status returned no VMs"
        return
    fi

    while read -r vm state; do
        case "$state" in
            running) log_pass "$vm is running" ;;
            not_created) ;;
            *) log_warn "$vm is $state" ;;
        esac
    done <<<"$states"

    if ! grep -qx "control-1 running" <<<"$states"; then
        log_fail "control-1 isn't running"
        return 1
    fi
}

check_kubernetes() {
    header "KUBERNETES CLUSTER"

    local nodes total ready pods bad
    nodes=$(kc "get nodes --no-headers")
    if [ -z "$nodes" ]; then
        log_fail "The cluster didn't answer on control-1"
        return 1
    fi

    total=$(wc -l <<<"$nodes")
    ready=$(awk '$2 == "Ready"' <<<"$nodes" | wc -l)
    if [ "$ready" -eq "$total" ]; then
        log_pass "Nodes: $ready of $total ready"
    else
        log_fail "Nodes: only $ready of $total ready"
    fi

    pods=$(kc "get pods -A --no-headers")
    if [ -z "$pods" ]; then
        log_fail "No pods found"
        return
    fi
    # A pod is healthy when it has finished, or is Running with all containers ready.
    # The "insecure" namespace is broken on purpose, so it isn't counted.
    bad=$(awk '{ split($3, r, "/") }
        $1 != "insecure" && $4 != "Completed" && ($4 != "Running" || r[1] != r[2])' <<<"$pods")
    if [ -z "$bad" ]; then
        log_pass "Pods: all $(grep -vc '^insecure ' <<<"$pods") healthy"
    else
        log_fail "Pods that aren't healthy:"
        awk '{print "    " $1 "/" $2 "  " $3 "  " $4}' <<<"$bad"
    fi
}

check_harbor() {
    header "HARBOR REGISTRY"

    local ip health
    local -a tls=(-k)
    ip=$(kc "get node control-1 -o jsonpath='{.status.addresses[?(@.type==\"InternalIP\")].address}'")
    if [ -z "$ip" ]; then
        log_fail "Couldn't read the address of control-1"
        return
    fi

    # Verify the certificate when the lab has copied Harbor's CA to this folder.
    if [ -s .harbor-ca.crt ]; then
        tls=(--cacert .harbor-ca.crt)
    else
        log_info "No .harbor-ca.crt here, so the certificate isn't verified"
    fi

    health=$(curl -s --max-time 10 "${tls[@]}" "https://${ip}:30001/api/v2.0/health")
    if grep -q '"status":"healthy"' <<<"$health"; then
        log_pass "Harbor is healthy at https://${ip}:30001"
    else
        log_fail "Harbor isn't healthy, or its certificate didn't verify (https://${ip}:30001)"
    fi

    log_info "Services exposed on a node port:"
    kc "get svc -A --no-headers" | awk '$3 == "NodePort" {print "    " $1 "/" $2 "  " $6}'
}

# CIS Kubernetes Benchmark. This starts a short-lived Job and needs internet.
check_kube_bench() {
    header "CIS BENCHMARK (kube-bench)"

    local job="kube-bench-validate-$$" summary
    log_info "Running kube-bench (this can take a few minutes)..."
    summary=$(on_master "curl -sfL https://raw.githubusercontent.com/aquasecurity/kube-bench/main/job-node.yaml \
        | sed 's/^  name: kube-bench-node\$/  name: $job/' | sudo k3s kubectl apply -f - >/dev/null \
        && sudo k3s kubectl wait --for=condition=complete --timeout=180s job/$job >/dev/null \
        && sudo k3s kubectl logs job/$job | grep -A4 '^== Summary total ==';
        sudo k3s kubectl delete job $job --ignore-not-found >/dev/null")

    if grep -q "^== Summary total ==" <<<"$summary"; then
        log_pass "kube-bench completed"
        awk '{print "    " $0}' <<<"$summary"
    else
        log_warn "kube-bench didn't finish; the other results still count"
    fi
}

print_summary() {
    header "SUMMARY"
    echo -e "Passed:   ${GREEN}${PASSED}${NC}"
    echo -e "Warnings: ${YELLOW}${WARNED}${NC}"
    echo -e "Failed:   ${RED}${FAILED}${NC}"
    [ "$FAILED" -eq 0 ]
}

main() {
    echo "DevOps lab validation"

    if ! command -v vagrant >/dev/null 2>&1; then
        log_fail "Vagrant isn't installed. Run this on your host."
        print_summary
        return
    fi

    check_system_requirements
    if check_vagrant && check_kubernetes; then
        check_harbor
        check_kube_bench
    fi
    print_summary
}

main "$@"
