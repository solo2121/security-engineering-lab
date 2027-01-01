# Lab Deployment Workflow Guide

Workflows for deploying and managing the security-engineering-lab. For the reverse operation — snapshot revert, VM rebuild, full teardown, and host network cleanup — see [`lab-reset-and-cleanup.md`](lab-reset-and-cleanup.md).

---

## Table of Contents

1. [Pre-Deployment Planning](#pre-deployment-planning)
2. [DevOps Linux Lab Deployment](#devops-linux-lab-deployment)
3. [AD Pentest Lab Deployment](#ad-pentest-lab-deployment)
4. [Post-Deployment Verification](#post-deployment-verification)
5. [Lab Management Strategies](#lab-management-strategies)
6. [Performance Optimization](#performance-optimization)

---

## Pre-Deployment Planning

### Resource Assessment

```bash
# Assess current system capacity
hostnamectl                    # OS info
nproc                          # CPU cores
free -h                        # RAM
df -h /var/lib/libvirt/images  # Disk space
virsh nodeinfo                 # Hypervisor info

# Example output for planning:
# CPU: 16 cores available
# RAM: 32GB available
# Disk: 500GB available SSD
# Can run: the `ad` profile of the AD lab (~21GB). Don't run a second lab at the same time.
```

### Planning

VM counts, memory and disk space for every profile are in the [resource planning table](../../../README.md#resource-planning-and-profiles). Each lab's README lists its VMs.

---

## DevOps Linux Lab Deployment

### Phase 1: Preparation (5 minutes)

```bash
# 1. Navigate to lab
cd ~/security-engineering-lab/labs/infrastructure/devops-linux-lab

# 2. Review configuration
cat Vagrantfile | head -50

# 3. Check prerequisites
vagrant version
vagrant plugin list | grep libvirt
virsh list

# 4. Verify connectivity
ping -c 1 8.8.8.8
```

### Phase 2: Box Preparation (10-30 minutes)

```bash
# 1. Pre-download the base box (slow the first time), from the repository root
vagrant box add boxes/ubuntu-2404.json

# Monitor download (in another terminal)
watch -n 2 'du -sh ~/.vagrant.d/boxes/solo2121-VAGRANTSLASH-ubuntu-2404/*/libvirt/box.img'

# 2. Verify box is cached
vagrant box list
# Expected: solo2121/ubuntu-2404 (libvirt, <version>)

# 3. Optional: Import into libvirt directly for speed
sudo virsh vol-list --pool default
```

### Phase 3: VM Creation (15-20 minutes)

```bash
# 1. Start all DevOps lab VMs (the default profile starts only two)
LAB_PROFILE=full VAGRANT_LOG=info vagrant up > deployment.log 2>&1 &

# 2. Monitor in separate terminal
watch -n 5 'vagrant status'
watch -n 5 'virsh list'
watch -n 2 'free -h | head -2'

# 3. Expected sequence:
# - control-1 boots first
# - Network provisioning
# - k3s installation
# - worker-1 and worker-2 boot in parallel
# - Worker registration to cluster

# 4. Check progress
tail -f deployment.log | grep -E "Running provisioner|k3s|cluster"
```

### Phase 4: Post-Deployment Verification (5 minutes)

```bash
# 1. Verify all VMs running
vagrant status

# 2. SSH into control plane
vagrant ssh control-1

# Inside VM:
# - Check nodes
sudo k3s kubectl get nodes -o wide

# - Check system pods
sudo k3s kubectl get pods -A

# - Check resources
free -h
df -h
systemctl status k3s

# Exit
exit

# 3. Test network
vagrant ssh control-1 -c 'ping -c 1 worker-1'

# 4. Document services
echo "=== Lab Services ===" > lab-services.txt
for vm in control-1 worker-1 worker-2; do
  echo "VM: $vm" >> lab-services.txt
  vagrant ssh $vm -c 'ip addr show eth1' >> lab-services.txt
done
cat lab-services.txt
```

---

## AD Pentest Lab Deployment

### Critical Deployment Order

```
Phase 1: Domain Controller (Critical - must be ready first)
  └─ DC01
  
Phase 2: Directory Services (Dependent on DC)
  ├─ CA01-ESC (Certificate Authority - AD CS ESC1/3/4/6/7/8 vulnerabilities)
  └─ DB01 (SQL Server)
  
Phase 3: Client/Attacker Systems (Once DC is ready)
  ├─ Kali (Attacker)
  ├─ Win11 (Domain workstation)
  ├─ Linux01 (Internal server)
  └─ Others
```

### Phase 1: Domain Controller Deployment (30-45 minutes)

```bash
cd ~/security-engineering-lab/labs/security/active-directory/base

# 1. Start ONLY the Domain Controller
vagrant up dc01

# 2. Monitor initialization (WILL BE SLOW - DC is large)
# (the AD base lab sets an empty libvirt prefix, so its domains are named exactly like the VMs: dc01, kali, ...)
watch -n 10 'virsh dominfo dc01 | grep -E "State|CPU"'

# 3. Check DC readiness (True once provisioning has finished)
vagrant winrm -e -c "Test-Path C:\DC-FINAL.txt" dc01

# 4. Verify DC services when ready
vagrant winrm -e -c "Get-ADDomain" dc01
# Expected: DNSRoot lab.local

# 5. Verify DNS, from Kali once it is up
vagrant ssh kali -c 'nslookup dc01.lab.local 172.28.128.21'

# 6. Create deployment checkpoint
virsh snapshot-create-as --domain dc01 ready-for-clients \
    --description "DC ready, clients can join"
```

### Phase 2: Services Deployment (20-30 minutes)

```bash
# 1. Start CA and DB
vagrant up ca01-esc db01

# 2. Monitor both
watch -n 10 'virsh list | grep -E "ca01-esc|db01"'

# 3. Verify services
vagrant winrm -e -c "certutil -ping" ca01-esc
vagrant winrm -c "Get-Service MSSQL*" db01

# 4. Wait for stability
sleep 300

# 5. Checkpoint after services ready
virsh snapshot-create-as --domain dc01 services-ready
virsh snapshot-create-as --domain ca01-esc services-ready
```

### Phase 3: Client/Attacker Deployment (15-25 minutes)

```bash
# 1. Deploy Kali attacker VM (important for testing)
vagrant up kali

# 2. Deploy domain clients
vagrant up win11 linux01

# 3. Deploy remaining systems (not in the default profile)
LAB_PROFILE=full vagrant up llm01 cloud-pentest
```

### Phase 4: Lab Verification (10 minutes)

```bash
# 1. Verify all VMs
vagrant status

# 2. Test DNS and reachability from Kali
vagrant ssh kali -c 'nslookup dc01.lab.local 172.28.128.21'
vagrant ssh kali -c 'ping -c 1 172.28.128.21'  # DC
vagrant ssh kali -c 'ping -c 1 172.28.128.23'  # DB

# 3. Validate optional services, if you started them
vagrant ssh kali -c 'curl -s http://172.28.128.60:8000/health'
vagrant ssh kali -c 'curl -s http://172.28.128.80:4566/_localstack/health'

# 4. Record lab state
echo "Lab deployed: $(date)" > lab-status.txt
vagrant status >> lab-status.txt
```

---

## Post-Deployment Verification

### Lab Validation

```bash
# Create validation script
cat > validate-lab.sh << 'EOF'
#!/bin/bash

echo "=== Lab Validation Report ==="
echo "Timestamp: $(date)"
echo

# Check VMs
echo "=== VM Status ==="
vagrant status

# Check Kubernetes (if applicable)
echo
echo "=== Kubernetes Status ==="
vagrant ssh control-1 -c 'kubectl get nodes' 2>/dev/null || echo "K3s not deployed"

# Check network
echo
echo "=== Network Validation ==="
virsh net-list

# Check storage
echo
echo "=== Storage Usage ==="
du -sh /var/lib/libvirt/images/

# Check resources
echo
echo "=== System Resources ==="
echo "Memory:"
free -h
echo
echo "CPU:"
nproc
echo

EOF

chmod +x validate-lab.sh
./validate-lab.sh
```

### Network Connectivity Tests (AD base lab)

```bash
vagrant ssh kali -c '
for ip in 172.28.128.21 172.28.128.23; do
  ping -c 1 -W 2 $ip >/dev/null && echo "$ip OK" || echo "$ip FAIL"
done
nmap -p 53,88,389,445,3389 172.28.128.21'
```

### Security Verification

```bash
vagrant winrm -e -c "Get-ADComputer -Filter *" dc01
vagrant winrm -e -c "Get-ADUser -Filter *" dc01
vagrant winrm -e -c "certutil -ping" ca01-esc
```

---

## Lab Management Strategies

### Strategy 1: Snapshots for Quick Recovery

```bash
# Create snapshots after successful deployment
# (AD base lab: the domain name is the VM name. DevOps lab: prefix it with devops-linux-lab_)
for vm in $(vagrant status | awk '/running/ {print $1}'); do
  virsh snapshot-create-as --domain $vm initial \
      --description "Clean deployment state"
done

# List all snapshots
virsh snapshot-list --all

# Revert to snapshot
# DevOps lab domains are named <lab-folder>_<vm> (devops-linux-lab_control-1); AD base lab domains
# are just the VM name (dc01). Check yours with `virsh list --all`.
virsh snapshot-revert --domain devops-linux-lab_control-1 initial

# Delete old snapshots
virsh snapshot-delete --domain devops-linux-lab_control-1 old-state
```

### Strategy 2: Resource Monitoring

```bash
# Continuous monitoring
watch -n 5 'virt-top --batch --iterations=1 | head -20'

# Or use individual commands
while true; do
  clear
  echo "=== Lab Resource Usage $(date) ==="
  virsh list --stats
  sleep 10
done
```

### Strategy 3: Backup and Recovery

```bash
# Backup Vagrant metadata
tar -czf vagrant-backup.tar.gz .vagrant/

# Backup VM images (requires shutdown)
vagrant suspend
tar -czf vm-images-backup.tar.gz /var/lib/libvirt/images/
vagrant resume

# Export VM definition
virsh dumpxml devops-linux-lab_control-1 > control-1.xml
```

### Strategy 4: Scaling Management

```bash
# Deploy only essential services
vagrant up dc01 kali

# Later, add more services (these VMs are in the full profile)
LAB_PROFILE=full vagrant up llm01 cloud-pentest

# Monitor resource impact
free -h
```

---

## Performance Optimization

### Pre-Deployment Optimization

```bash
# 1. Disable unnecessary services
sudo systemctl disable bluetooth
sudo systemctl disable cups

# 2. Adjust swappiness
echo 'vm.swappiness = 10' | sudo tee -a /etc/sysctl.conf
sudo sysctl -p

# 3. Increase file descriptors
echo 'fs.file-max = 2097152' | sudo tee -a /etc/sysctl.conf
echo '* soft nofile 65536' | sudo tee -a /etc/security/limits.conf
echo '* hard nofile 65536' | sudo tee -a /etc/security/limits.conf

# 4. Enable CPU performance mode
sudo cpupower frequency-set -g performance
```

### During-Deployment Optimization

```bash
# 1. Disable auto-updates during deployment
sudo systemctl stop apt-daily-upgrade
sudo systemctl mask apt-daily-upgrade

# 2. Monitor and adjust
virt-top

# 3. If sluggish, reduce VM count
vagrant suspend worker-2

# 4. Re-enable when done
sudo systemctl unmask apt-daily-upgrade
sudo systemctl start apt-daily-upgrade
```

### Post-Deployment Optimization

```bash
# 1. Enable CPU frequency scaling
sudo cpupower frequency-set -g powersave

# 2. Re-enable services
sudo systemctl enable bluetooth
sudo systemctl enable cups

# 3. Monitor long-term stability
watch -n 30 'free -h && echo "---" && df -h /var/lib/libvirt/images'

# 4. Clean up temporary files
vagrant box prune
```

---

## Troubleshooting Deployment Issues

### Issue: DC Won't Boot

```bash
# Check VM status
virsh dominfo dc01

# Check libvirt logs
sudo journalctl -u libvirtd -n 50

# Try manual boot
virsh start dc01

# If still fails, check disk
virsh domblklist dc01
sudo qemu-img info /var/lib/libvirt/images/dc01_disk0.qcow2

# Last resort: rebuild
vagrant destroy dc01
vagrant up dc01
```

### Issue: Network Issues After DC Boot

```bash
virsh net-list --all
vagrant ssh kali -c 'ip addr; nslookup dc01.lab.local 172.28.128.21'
vagrant reload <vm-name>
```

### Issue: Out of Memory During Deployment

```bash
# Check current usage
free -h

# Reduce VM memory if possible
# Edit Vagrantfile:
# libvirt.memory = 1024  # Reduce from 2048

# Or suspend non-essential VMs
vagrant suspend worker-2

# Monitor memory
watch -n 2 'free -h'
```

---

## Quick Reference: Deployment Checklist

- [ ] System requirements verified (CPU, RAM, disk)
- [ ] Libvirt installed and service running
- [ ] Vagrant installed with libvirt plugin
- [ ] Network configured (default or custom)
- [ ] Base boxes downloaded
- [ ] Lab directory checked out
- [ ] Resource allocation planned
- [ ] Snapshots planned
- [ ] Deployment order understood
- [ ] Monitoring setup ready
- [ ] Backup strategy prepared
- [ ] Recovery plan documented

---

**Last Updated:** 2026-12-27
