#!/bin/bash
# Five checks for Ubuntu, for a server without Python. Run it with sudo.
# The numbers are those of the CIS Ubuntu Linux 22.04 LTS Benchmark v3.0.0.
# Author: Ali AlEnezi

echo "Ubuntu checks, numbers of the CIS Ubuntu Linux 22.04 LTS Benchmark v3.0.0"
echo ""

# 1.1.1.1 - Ensure cramfs kernel module is not available
echo "[1.1.1.1] Checking the cramfs kernel module..."
if lsmod 2>/dev/null | grep -q "^cramfs "; then
    echo "FAIL: cramfs is loaded"
elif ! command -v modprobe >/dev/null; then
    echo "SKIP: modprobe is not on this system"
elif modprobe -n -v cramfs 2>&1 | grep -Eq "install /bin/(true|false)|Module cramfs not found"; then
    echo "PASS: cramfs cannot be loaded"
else
    echo "FAIL: cramfs is not loaded, but nothing stops it from loading"
fi

# 4.1.2 - Ensure ufw service is configured
echo "[4.1.2] Checking UFW firewall..."
if ufw status 2>/dev/null | grep -q "Status: active"; then
    echo "PASS: UFW is active"
else
    echo "FAIL: UFW is not active"
fi

# 5.4.1.1 - Ensure password expiration is configured
echo "[5.4.1.1] Checking password expiration..."
max_days=$(awk '$1 == "PASS_MAX_DAYS" {print $2; exit}' /etc/login.defs)
if [ "${max_days:-0}" -gt 0 ] && [ "${max_days:-0}" -le 365 ]; then
    echo "PASS: Password expiration is $max_days days"
else
    echo "FAIL: Password expiration is ${max_days:-not set} (should be 365 days or less)"
fi

# 6.2.1.1 - Ensure auditd packages are installed
echo "[6.2.1.1] Checking auditd installation..."
if dpkg -s auditd &>/dev/null; then
    echo "PASS: auditd is installed"
else
    echo "FAIL: auditd is not installed"
fi

# 7.1.5 - Ensure access to /etc/shadow is configured
echo "[7.1.5] Checking access to /etc/shadow..."
perms=$(stat -c %a /etc/shadow)
owner=$(stat -c %U /etc/shadow)
if [ $(( 0$perms & ~0640 )) -eq 0 ] && [ "$owner" = "root" ]; then
    echo "PASS: /etc/shadow has mode $perms and belongs to $owner"
else
    echo "FAIL: /etc/shadow has mode $perms and belongs to $owner"
fi

echo ""
echo "Done"
