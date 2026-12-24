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
  type        = string
  description = "Path to the Windows Server 2022 evaluation ISO."
}

variable "iso_checksum" {
  type        = string
  description = "sha256:<hash> of that ISO."
}

variable "headless" {
  type    = bool
  default = true
}

locals {
  name = "windows-server-2022"
  # Absolute paths. With "./" paths Packer cannot copy a folder onto the CD.
  cd_files = [
    "${abspath(path.root)}/answer_files/autounattend.xml",
    "${abspath(path.root)}/answer_files/sysprep-unattend.xml",
    "${abspath(path.root)}/drivers/2k22/viostor",
    "${abspath(path.root)}/drivers/2k22/NetKVM",
    "${abspath(path.root)}/../scripts/windows-vagrant.ps1",
    "${abspath(path.root)}/../scripts/SetupComplete.cmd",
  ]
  shutdown_command = "powershell -NoProfile -ExecutionPolicy Bypass -File C:\\Windows\\Temp\\windows-sysprep.ps1"
}

source "qemu" "windows" {
  iso_url      = var.iso_url
  iso_checksum = var.iso_checksum
  cd_files     = local.cd_files
  cd_label     = "PROVISION"

  accelerator    = "kvm"
  cpu_model      = "host"
  cpus           = 4
  memory         = 4096
  disk_size      = "61440M"
  disk_interface = "virtio"
  net_device     = "e1000"
  format         = "qcow2"
  headless       = var.headless

  output_directory = "output/${local.name}-qemu"
  boot_wait        = "3s"
  boot_command     = ["<spacebar><spacebar>"]

  communicator     = "winrm"
  winrm_username   = "vagrant"
  winrm_password   = "vagrant"
  winrm_timeout    = "2h"
  shutdown_command = local.shutdown_command
  shutdown_timeout = "30m"
}

source "virtualbox-iso" "windows" {
  iso_url      = var.iso_url
  iso_checksum = var.iso_checksum
  cd_files     = local.cd_files
  cd_label     = "PROVISION"

  guest_os_type        = "Windows2022_64"
  cpus                 = 4
  memory               = 4096
  disk_size            = 61440
  hard_drive_interface = "sata"
  iso_interface        = "sata"
  guest_additions_mode = "attach"
  headless             = var.headless

  output_directory = "output/${local.name}-vbox"
  boot_wait        = "3s"
  boot_command     = ["<spacebar><spacebar>"]

  communicator     = "winrm"
  winrm_username   = "vagrant"
  winrm_password   = "vagrant"
  winrm_timeout    = "2h"
  shutdown_command = local.shutdown_command
  shutdown_timeout = "30m"
}

build {
  sources = ["source.qemu.windows", "source.virtualbox-iso.windows"]

  provisioner "powershell" {
    script = "${path.root}/../scripts/windows-guest-tools.ps1"
  }

  provisioner "windows-restart" {}

  provisioner "powershell" {
    script = "${path.root}/../scripts/windows-cleanup.ps1"
  }

  provisioner "file" {
    source      = "${path.root}/../scripts/windows-sysprep.ps1"
    destination = "C:\\Windows\\Temp\\windows-sysprep.ps1"
  }

  post-processor "vagrant" {
    output               = "output/${local.name}-{{.Provider}}.box"
    vagrantfile_template = "${path.root}/vagrantfile.template"
  }
}
