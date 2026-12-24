#!/bin/sh
# vtnet0 becomes LAN with DHCP (Vagrant's network), and root may log in over SSH.
set -eu

cat > /tmp/edit.php <<'PHP'
<?php
$file = '/conf/config.xml';
$c = simplexml_load_file($file);

unset($c->interfaces->wan, $c->interfaces->lan);
$lan = $c->interfaces->addChild('lan');
$lan->addChild('if', 'vtnet0');
$lan->addChild('enable', '1');
$lan->addChild('ipaddr', 'dhcp');

// The box must never hand out DHCP leases on Vagrant's network.
unset($c->dhcpd, $c->dhcpdv6, $c->dnsmasq, $c->gateways);
if (isset($c->OPNsense)) {
    unset($c->OPNsense->Kea);
}

unset($c->system->ssh);
$ssh = $c->system->addChild('ssh');
$ssh->addChild('enabled', 'enabled');
$ssh->addChild('permitrootlogin', '1');
$ssh->addChild('passwordauth', '1');

$c->asXML($file);
PHP
php /tmp/edit.php
/usr/local/etc/rc.reload_all
configctl openssh restart
