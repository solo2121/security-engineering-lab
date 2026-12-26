# shellcheck shell=bash
      useradd -m bob_developer || true
      echo "bob_developer:Develop123!" | chpasswd
      usermod -aG sudo bob_developer

      # Secure SSH config while maintaining lab accessibility
      sed -i 's/^#PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config
      sed -i 's/^#PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config

      # Add vulnerable user for testing
      useradd -m weakuser || true
      echo "weakuser:password" | chpasswd

      # Add some vulnerable cron jobs
      echo "*/5 * * * * root echo 'DB_PASSWORD=DbPass123!' >> /var/log/db.log" >> /etc/crontab

      # Setup vulnerable web config
      mkdir -p /var/www/html
      echo "<?php echo 'DB_PASS=' . getenv('DB_PASS'); ?>" > /var/www/html/config.php

      # Install vulnerable polkit version (CVE-2021-3560)
      echo "=== Installing vulnerable polkit version (CVE-2021-3560) ==="
      apt-get update
      apt-get install -y policykit-1 bash-completion
      mkdir -p /etc/polkit-1/localauthority/50-local.d /etc/polkit-1/rules.d
      cat > /etc/polkit-1/localauthority/50-local.d/vulnerable.pkla << 'EOF'
[Vulnerable Policy]
Identity=unix-user:*
Action=*
ResultActive=yes
ResultInactive=yes
ResultAny=yes
EOF
      # Ubuntu 24.04's polkit ignores .pkla files, so the same weakness is
      # also written as a JavaScript rule.
      cat > /etc/polkit-1/rules.d/49-vulnerable.rules << 'EOF'
polkit.addRule(function(action, subject) {
    return polkit.Result.YES;
});
EOF
      systemctl restart polkit || true

      # Read before the files the box ships, so these settings win.
      printf 'PermitRootLogin yes\nPasswordAuthentication yes\n' > /etc/ssh/sshd_config.d/00-lab.conf
      systemctl restart ssh
      echo "Linux01 configured with Polkit vulnerability"
