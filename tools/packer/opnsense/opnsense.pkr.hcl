packer {
  required_plugins {
    qemu = {
      source  = "github.com/hashicorp/qemu"
      version = "~> 1.1"
    }
    vagrant = {
      source  = "github.com/hashicorp/vagrant"
      version = "~> 1.1"
    }
  }
}

variable "image" {
  type        = string
  description = "Path to the unpacked OPNsense nano image (.img)."
}

variable "headless" {
  type    = bool
  default = true
}

source "qemu" "opnsense" {
  iso_url          = var.image
  iso_checksum     = "none"
  disk_image       = true
  output_directory = "output/opnsense-qemu"
  disk_size        = "20480M"
  memory           = 2048
  cpus             = 2
  cpu_model        = "host"
  accelerator      = "kvm"
  format           = "qcow2"
  disk_interface   = "virtio"
  net_device       = "virtio-net"
  headless         = var.headless
  http_directory   = "${path.root}/http"
  ssh_username     = "root"
  ssh_password     = "opnsense"
  ssh_timeout      = "20m"
  shutdown_command = "shutdown -p now"

  # Log in on the console, open the shell (menu 8), give the card a temporary
  # address on QEMU's network and run setup.sh from this folder.
  boot_wait = "3m"
  boot_command = [
    "root<enter><wait5>",
    "opnsense<enter><wait10>",
    "8<enter><wait5>",
    "ifconfig vtnet0 inet 10.0.2.15/24 up<enter><wait5>",
    "fetch -o /tmp/setup.sh http://{{ .HTTPIP }}:{{ .HTTPPort }}/setup.sh<enter><wait10>",
    "sh /tmp/setup.sh<enter>",
  ]
}

build {
  sources = ["source.qemu.opnsense"]

  post-processor "vagrant" {
    output               = "output/opnsense-{{ .Provider }}.box"
    vagrantfile_template = "${path.root}/vagrantfile.template"
  }
}
