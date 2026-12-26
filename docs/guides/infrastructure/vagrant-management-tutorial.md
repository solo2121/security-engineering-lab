
---

# Vagrant with Libvirt (KVM) Management Guide

Installing, configuring and troubleshooting Vagrant with the libvirt provider on a Linux host.

---

## Table of Contents

1. Introduction
2. Prerequisites
3. Full Installation Guide
4. Libvirt Storage Pool Management
5. Basic VM Operations
6. Advanced Configuration
7. Networking Deep Dive
8. Snapshot Management
9. Performance Optimization
10. Troubleshooting Guide
11. Complete Vagrantfile Examples
12. Best Practices

---

## 1. Introduction

Libvirt with KVM runs guests on the Linux kernel's own hypervisor, with no emulation layer. Vagrant with the libvirt provider is the setup these labs use on Linux hosts; VirtualBox is the alternative on other hosts. Guests run on KVM, so CPU-bound work runs close to native speed.

---

## 2. Prerequisites

### Hardware Requirements:

* Intel VT-x or AMD-V capable CPU
* Minimum 8GB RAM (16GB recommended)
* 20GB free disk space

### Software Requirements:

* Linux distribution (Ubuntu/Debian/RHEL/CentOS)
* KVM kernel modules enabled
* QEMU 3.0+
* Libvirt 5.0+
* Vagrant 2.2+

### Verify KVM Support:

```bash
egrep -c '(vmx|svm)' /proc/cpuinfo
```

If output is greater than 0, virtualization is supported.

```bash
kvm-ok
lsmod | grep kvm
```

---

## 3. Complete Installation Guide

### 3.1 Install Base Packages

```bash
sudo apt update && sudo apt full-upgrade -y

sudo apt install -y qemu qemu-kvm libvirt-daemon-system libvirt-clients \
bridge-utils virt-manager cpu-checker libguestfs-tools
```

---

### 3.2 Configure User Permissions

```bash
sudo usermod -aG libvirt $(whoami)
sudo usermod -aG kvm $(whoami)
newgrp libvirt
```

---

### 3.3 Install Vagrant and Plugins

```bash
curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg

echo "deb [arch=amd64 signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list

sudo apt update && sudo apt install vagrant -y
```

Install plugins:

```bash
vagrant plugin install vagrant-libvirt
vagrant plugin install vagrant-mutate
```

---

### 3.4 Verify Installation

```bash
virsh list --all
systemctl is-active libvirtd
vagrant --version
```

---

## 4. Libvirt Storage Pool Management

### 4.1 Check Storage Pools

```bash
virsh pool-list --all
virsh pool-info default
```

---

### 4.2 Recreate Default Pool

```bash
sudo mkdir -p /var/lib/libvirt/images
sudo chown -R root:libvirt /var/lib/libvirt/images
sudo chmod -R 775 /var/lib/libvirt/images

virsh pool-define-as --name default --type dir --target /var/lib/libvirt/images
virsh pool-start default
virsh pool-autostart default
```

---

### 4.3 Additional Storage Pool

```bash
sudo mkdir -p /mnt/vm-storage
sudo chown root:libvirt /mnt/vm-storage
sudo chmod 775 /mnt/vm-storage

virsh pool-define-as --name fast-storage --type dir --target /mnt/vm-storage
virsh pool-start fast-storage
virsh pool-autostart fast-storage
```

---

## 5. Basic VM Operations

### Initialize VM

```bash
mkdir -p ~/vagrant-projects/ubuntu && cd ~/vagrant-projects/ubuntu
vagrant box add --name solo2121/ubuntu-2404 --provider libvirt \
  --checksum-type sha256 --checksum 814ca5bf4fecf508ca2ddefe9df62c58c2daca01c282045366dd142c1f4a0717 \
  https://github.com/solo2121/security-engineering-lab/releases/download/boxes-v1.0.0/ubuntu-2404-libvirt.box
vagrant init solo2121/ubuntu-2404
```

This is the Ubuntu 24.04 box built from [`tools/packer`](../../../tools/packer/README.md), for libvirt only. It uses the known `vagrant` login, so keep it on isolated lab networks.

> HashiCorp's box service closes on 2026-12-31, so boxes downloaded by name from it, such as `generic/*` and `bento/*`, may stop downloading.

---

### Start VM

```bash
vagrant up --provider=libvirt
```

---

### SSH Access

```bash
vagrant ssh
```

---

### VM Control

```bash
vagrant suspend
vagrant resume
vagrant halt
vagrant destroy
```

---

### Status

```bash
vagrant status
vagrant global-status
```

---

## 6. Advanced Configuration

### CPU and Memory

```ruby
config.vm.provider :libvirt do |libvirt|
  libvirt.memory = 4096
  libvirt.cpus = 4
  libvirt.cpu_mode = "host-passthrough"
  libvirt.nested = true
end
```

---

### Disk Configuration

```ruby
libvirt.disk_bus = "virtio"
libvirt.disk_size = "50G"
```

---

### Additional Disks

```ruby
libvirt.storage :file, size: "20G", type: "qcow2"
```

---

## 7. Networking Deep Dive

### NAT Network

```ruby
config.vm.network "private_network", type: "nat"
```

---

### Bridged Network

```ruby
config.vm.network "public_network", dev: "br0", mode: "bridge"
```

---

### Static IP Network

```ruby
config.vm.network "private_network", ip: "192.168.50.4"
```

---

## 8. Snapshot Management

```bash
vagrant snapshot save "clean-install"
vagrant snapshot list
vagrant snapshot restore "clean-install"
vagrant snapshot delete "clean-install"
```

---

## 9. Performance Optimization

### Hugepages

```ruby
libvirt.memory_backing :hugepages
```

---

### CPU Pinning

```ruby
libvirt.cputune :vcpupin => [
  { :vcpu => 0, :cpuset => "0" },
  { :vcpu => 1, :cpuset => "1" }
]
```

---

### IO Threads

```ruby
libvirt.io_threads = 4
```

---

## 10. Troubleshooting Guide

### Storage Pool Issues

```bash
virsh pool-destroy default
virsh pool-undefine default
```

---

### Permission Issues

```bash
sudo chown -R root:libvirt /var/lib/libvirt
sudo chmod -R 775 /var/lib/libvirt
```

---

### Logs

```bash
journalctl -u libvirtd -f
sudo cat /var/log/libvirt/qemu/*.log
vagrant up --debug > vagrant.log
```

---

## 11. Complete Vagrantfile Examples

### Basic

```ruby
Vagrant.configure("2") do |config|
  config.vm.box = "solo2121/ubuntu-2404"

  config.vm.provider :libvirt do |libvirt|
    libvirt.memory = 2048
    libvirt.cpus = 2
  end
end
```

---

### Advanced

```ruby
Vagrant.configure("2") do |config|
  config.vm.box = "almalinux/10"
  config.vm.box_server_url = "https://vagrant.almalinux.org"  # AlmaLinux hosts its own boxes

  config.vm.provider :libvirt do |libvirt|
    libvirt.memory = 4096
    libvirt.cpus = 4
    libvirt.cpu_mode = "host-passthrough"
    libvirt.nested = true
    libvirt.storage_pool_name = "fast-storage"
  end

  config.vm.provision "shell", inline: <<-SHELL
    dnf update -y
    dnf install -y epel-release
  SHELL
end
```

---

## 12. Best Practices

* Version control all Vagrantfiles
* Document infrastructure clearly
* Clean unused VMs regularly
* Monitor resources with `virt-top`
* Use reproducible box versions
* Avoid hardcoding environment-specific values
* Test configurations before production use

---

## If you take this beyond a lab

Consider:

* Network isolation (VLANs or separate bridges)
* Storage optimization (LVM or ZFS)
* Automation tools (Ansible, Terraform)
* Monitoring (Prometheus, Grafana)

Official references:

* [https://libvirt.org/docs.html](https://libvirt.org/docs.html)
* [https://developer.hashicorp.com/vagrant/docs](https://developer.hashicorp.com/vagrant/docs)

---

