#!/bin/bash
# Runs once per container start, before systemd: simulated disks, BIOS, SELinux.
set -u; umask 022
grep -q 'lab.example.com control$' /etc/hosts || {
  me=$(hostname); grep -v " $me " /etc/lab/hosts >> /etc/hosts; }

mkdir -p /run/lab
VDA=${LAB_VDA_GB:-10} VDB=${LAB_VDB_GB:-0}
echo "VDA_GB=$VDA VDB_GB=$VDB" | tr ' ' '\n' > /run/lab/node.env

# A container shares the host's boot id; Ansible's reboot module needs a new one.
cat /proc/sys/kernel/random/uuid > /run/lab/boot_id
mount --bind /run/lab/boot_id /proc/sys/kernel/random/boot_id

# Hide the host's real disks, then show vda/vdb as the exam nodes have them.
if [ "$(stat -f -c %T /dev)" = tmpfs ] && [ ! -e /dev/.lab ]; then
  find /dev -maxdepth 1 -type b ! -name 'loop*' -delete
fi
B=/run/lab/sysblock
disk() {
  mkdir -p $B/$1/{device,queue}
  echo $(( $2 * 2097152 )) > $B/$1/size
  echo 512 > $B/$1/queue/logical_block_size; echo 1 > $B/$1/queue/rotational
  echo '[mq-deadline] none' > $B/$1/queue/scheduler; echo 0 > $B/$1/removable
  echo 0x1af4 > $B/$1/device/vendor
}
disk vda "$VDA"
mkdir -p $B/vda/vda1; echo 2048 > $B/vda/vda1/start; echo $(( VDA * 2097152 - 4096 )) > $B/vda/vda1/size
[ "$VDB" -gt 0 ] && disk vdb "$VDB"
mount --bind $B /sys/block

if [ -d /sys/devices/virtual/dmi/id ]; then
  mkdir -p /run/lab/dmi; cd /run/lab/dmi || exit 1
  echo 1.15.0-1.el9 > bios_version; echo SeaBIOS > bios_vendor; echo 04/01/2014 > bios_date
  echo 'KVM' > product_name; echo 'Red Hat' > sys_vendor; echo 1 > chassis_type
  mount --bind /run/lab/dmi /sys/devices/virtual/dmi/id; cd /
fi

/usr/local/sbin/lab-selinux --boot
/usr/local/sbin/lab-lvm --boot
/usr/local/sbin/lab-firewall-probe
exec /usr/sbin/init
