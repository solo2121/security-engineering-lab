# VM table
# VM_CONFIG: box, size, VLAN and host number for every VM.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

# ==============================================================================
# DATA-DRIVEN VM CONFIGURATION
# ==============================================================================
# Windows boxes are the ones you build with tools/packer (see labs/boxes.rb).
# DB01 and print01 use the Server 2022 box too, unless WIN2019_BOX is set.
# Override any box with WIN2022_BOX, WIN2019_BOX, WIN11_BOX, UBUNTU2404_BOX or
# JUICE_SHOP_BOX.
# Ubuntu 24.04 box for linux01, llm01, cloud-pentest and juice-shop.
UBUNTU2404_BOX = ENV.fetch('UBUNTU2404_BOX') { own_box('ubuntu-2404', 'bento/ubuntu-24.04') }
JUICE_SHOP_BOX = ENV.fetch('JUICE_SHOP_BOX', UBUNTU2404_BOX)
WIN2022_BOX = ENV.fetch('WIN2022_BOX') do
  own_box('windows-server-2022', 'gusztavvargadr/windows-server-2022-standard')
end
WIN2019_BOX = ENV.fetch('WIN2019_BOX', WIN2022_BOX)
WIN11_BOX = ENV.fetch('WIN11_BOX', 'solo2121/windows-11')
OPNSENSE_BOX = ENV.fetch('OPNSENSE_BOX') { own_box('opnsense', 'harmonnine/opnsense') }
KALI_BOX = ENV.fetch('KALI_BOX') { own_box('kali-rolling', 'kalilinux/rolling') }
# Only the official box has a version worth pinning.
KALI_BOX_VERSION = ENV.fetch('KALI_BOX_VERSION') { KALI_BOX == 'kalilinux/rolling' ? '2026.1.0' : '>= 0' }

VM_CONFIG = {
  'opnsense' => {
    box: OPNSENSE_BOX,
    box_version: 'latest', memory: 2048, cpus: 2, disk_size: 20,
    hostname: 'opnsense', guest: :linux, vlan: 10, host_number: 1, autostart: true,
    ssh_username: 'root', ssh_password: 'opnsense',
    health_check: { type: :http, port: 80, path: '/', timeout: 300 }
  },
  'DC01' => {
    box: WIN2022_BOX, box_version: 'latest', memory: 4096, cpus: 2, disk_size: 60,
    hostname: 'dc01', guest: :windows, vlan: 10, host_number: 21, autostart: true, primary: true,
    health_check: { type: :winrm, port: 5985, timeout: 1200, marker: 'C:\\DC-FINAL.txt' }
  },
  'kali' => {
    # Defaults to our Kali box; override with KALI_BOX / KALI_BOX_VERSION
    # to use Parrot Security or another Debian-based box instead, e.g.:
    #   KALI_BOX=ParrotSec/Parrot-security-7.3-libvirt-amd64 KALI_BOX_VERSION=7.3 vagrant up
    box: KALI_BOX, box_version: KALI_BOX_VERSION, memory: 4096, cpus: 2, disk_size: 80,
    hostname: 'kali.lab.local', guest: :linux, vlan: 99, host_number: 10, autostart: true, nat_ip: '192.168.100.180',
    health_check: { type: :ssh, port: 22, timeout: 300 }
  },
  'CA01-ESC' => {
    box: WIN2022_BOX, box_version: 'latest', memory: 4096, cpus: 2, disk_size: 60,
    hostname: 'ca01-esc', guest: :windows, vlan: 10, host_number: 25, autostart: true
  },
  'DB01' => {
    box: WIN2019_BOX, box_version: 'latest', memory: 4096, cpus: 2, disk_size: 80,
    hostname: 'db01', guest: :windows, vlan: 10, host_number: 23, autostart: true
  },
  'WIN11' => {
    box: WIN11_BOX, box_version: 'latest', memory: 4096, cpus: 2, disk_size: 64,
    hostname: 'win11', guest: :windows, vlan: 20, host_number: 30, autostart: true
  },
  'linux01' => {
    box: UBUNTU2404_BOX, box_version: 'latest', memory: 1024, cpus: 1, disk_size: 20,
    hostname: 'linux01', guest: :linux, vlan: 30, host_number: 72, autostart: true
  },
  'print01' => {
    box: WIN2019_BOX, box_version: 'latest', memory: 2048, cpus: 2, disk_size: 40,
    hostname: 'print01', guest: :windows, vlan: 30, host_number: 73, autostart: true
  },
  'llm01' => {
    box: UBUNTU2404_BOX, box_version: 'latest', memory: 8192, cpus: 4, disk_size: 100,
    hostname: 'llm01', guest: :linux, vlan: 30, host_number: 60, autostart: true
  },
  'cloud-pentest' => {
    box: UBUNTU2404_BOX, box_version: 'latest', memory: 2048, cpus: 2, disk_size: 40,
    hostname: 'cloud-pentest', guest: :linux, vlan: 30, host_number: 80, autostart: true
  },
  'juice-shop' => {
    box: JUICE_SHOP_BOX, box_version: 'latest', memory: 2048, cpus: 2, disk_size: 20,
    hostname: 'juice-shop', guest: :linux, vlan: 40, host_number: 15, autostart: true
  }
}
