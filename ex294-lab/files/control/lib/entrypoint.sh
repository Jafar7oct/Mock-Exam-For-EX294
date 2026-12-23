#!/bin/bash
grep -q 'content.lab.example.com' /etc/hosts || {
  me=$(hostname); grep -v " $me " /etc/lab/hosts >> /etc/hosts; }
[ -f "/usr/share/zoneinfo/${TZ:-}" ] && ln -sf "/usr/share/zoneinfo/$TZ" /etc/localtime
rm -f /run/nologin /var/run/nologin
umask 022; install -d -m 0755 /run/sshd
exec /usr/sbin/sshd -D -e
