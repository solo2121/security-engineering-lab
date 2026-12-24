packer {
  required_plugins {
    qemu = {
      source  = "github.com/hashicorp/qemu"
      version = "~> 1.1"
    }
    virtualbox = {
      source  = "github.com/hashicorp/virtualbox"
      version = "~> 1.1"
    }
    vagrant = {
      source  = "github.com/hashicorp/vagrant"
      version = "~> 1.1"
    }
  }
}

variable "iso_url" {
  type    = string
  default = "https://repo.almalinux.org/almalinux/10/isos/x86_64/AlmaLinux-10.3-x86_64-minimal.iso"
}

variable "iso_checksum" {
  type    = string
  default = "file:https://repo.almalinux.org/almalinux/10/isos/x86_64/CHECKSUM"
}

variable "headless" {
  type    = bool
  default = true
}

locals {
  name         = "almalinux-10"
  boot_command = ["<wait><up><wait>e<wait><down><wait><down><wait><end><wait> inst.text inst.ks=http://{{ .HTTPIP }}:{{ .HTTPPort }}/ks.cfg <leftCtrlOn>x<leftCtrlOff>"]
}

source "qemu" "alma" {
  iso_url          = var.iso_url
  iso_checksum     = var.iso_checksum
  output_directory = "output/${local.name}-qemu"
  disk_size        = "30720M"
  memory           = 4096
  cpus             = 2
  cpu_model        = "host"
  accelerator      = "kvm"
  format           = "qcow2"
  disk_interface   = "virtio"
  disk_discard       = "unmap"
  disk_detect_zeroes = "unmap"
  net_device       = "virtio-net"
  headless         = var.headless
  http_directory   = "${path.root}/http"
  boot_wait        = "10s"
  boot_command     = local.boot_command
  ssh_username     = "vagrant"
  ssh_password     = "vagrant"
  ssh_timeout      = "60m"
  shutdown_command = "echo vagrant | sudo -S shutdown -P now"
}

source "virtualbox-iso" "alma" {
  iso_url              = var.iso_url
  iso_checksum         = var.iso_checksum
  output_directory     = "output/${local.name}-virtualbox"
  guest_os_type        = "RedHat_64"
  disk_size            = 30720
  memory               = 4096
  cpus                 = 2
  hard_drive_interface = "sata"
  guest_additions_mode = "upload"
  guest_additions_path = "VBoxGuestAdditions.iso"
  headless             = var.headless
  http_directory       = "${path.root}/http"
  boot_wait            = "10s"
  boot_command         = local.boot_command
  ssh_username         = "vagrant"
  ssh_password         = "vagrant"
  ssh_timeout          = "60m"
  shutdown_command     = "echo vagrant | sudo -S shutdown -P now"
  vboxmanage = [
    ["modifyvm", "{{ .Name }}", "--nat-localhostreachable1", "on"],
  ]
}

build {
  sources = ["source.qemu.alma", "source.virtualbox-iso.alma"]

  provisioner "shell" {
    scripts = [
      "${path.root}/../scripts/vagrant.sh",
      "${path.root}/../scripts/guest-tools.sh",
      "${path.root}/../scripts/network.sh",
      "${path.root}/../scripts/cleanup.sh",
    ]
    environment_vars = ["BUILDER=${source.type}"]
    execute_command  = "echo vagrant | sudo -S env {{ .Vars }} bash {{ .Path }}"
  }

  post-processor "vagrant" {
    output               = "output/${local.name}-{{ .Provider }}.box"
    vagrantfile_template = "${path.root}/../vagrantfile.linux"
  }
}
