# EX294 practice lab - Rocky Linux 9 (binary-compatible rebuild of RHEL 9).
# Three targets are built from this one file: node, node-dev and control.
ARG BASE=rockylinux/rockylinux:9

# ---------------------------------------------------------------- shared base
FROM ${BASE} AS base
# nodocs would strip the role examples and man pages you are allowed to use.
RUN sed -i '/^tsflags=nodocs/d' /etc/dnf/dnf.conf \
 && dnf -y update \
 && dnf -y install --allowerasing \
      openssh-server openssh-clients sudo iproute iputils procps-ng passwd \
      hostname vim-enhanced wget less tar gzip findutils diffutils which \
      python3 util-linux \
 && dnf clean all
ENV LANG=C.UTF-8 container=docker
RUN echo 'LANG=C.UTF-8' > /etc/locale.conf \
 && useradd -m greg && echo 'greg:redhat' | chpasswd \
 && echo 'greg ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/greg \
 && echo 'Defaults secure_path = /usr/local/sbin:/usr/local/bin:/sbin:/bin:/usr/sbin:/usr/bin' > /etc/sudoers.d/lab-path \
 && chmod 0440 /etc/sudoers.d/greg /etc/sudoers.d/lab-path \
 && rm -f /run/nologin \
 && for f in /etc/pam.d/sshd /etc/pam.d/crond /etc/pam.d/login; do \
      [ -f "$f" ] && sed -i 's/^session\s\+required\s\+pam_loginuid.so/session optional pam_loginuid.so/' "$f"; done; true
COPY files/ssh/host_key     /etc/ssh/ssh_host_ed25519_key
COPY files/ssh/host_key.pub /etc/ssh/ssh_host_ed25519_key.pub
COPY files/ssh/sshd.conf    /etc/ssh/sshd_config.d/01-lab.conf
COPY files/lab-hosts        /etc/lab/hosts
RUN chmod 0600 /etc/ssh/ssh_host_ed25519_key /etc/ssh/sshd_config.d/01-lab.conf

# -------------------------------------------------------------- managed nodes
FROM base AS node
RUN dnf -y install --allowerasing \
      util-linux systemd dbus cronie firewalld python3-firewall e2fsprogs xfsprogs grubby \
      selinux-policy-targeted policycoreutils policycoreutils-python-utils \
      python3-libselinux python3-policycoreutils \
 && dnf clean all \
 && if [ -f /etc/pam.d/crond ]; then sed -i 's/^session\s\+required\s\+pam_loginuid.so/session optional pam_loginuid.so/' /etc/pam.d/crond; fi
# Units that make no sense in a container, or would touch the host kernel.
RUN cd /etc/systemd/system && for u in \
      getty.target console-getty.service systemd-udevd.service \
      systemd-udevd-kernel.socket systemd-udevd-control.socket \
      systemd-udev-trigger.service systemd-udev-settle.service \
      systemd-remount-fs.service systemd-modules-load.service \
      systemd-sysctl.service systemd-binfmt.service systemd-hwdb-update.service \
      proc-sys-fs-binfmt_misc.automount proc-sys-fs-binfmt_misc.mount \
      sys-kernel-config.mount sys-kernel-debug.mount sys-kernel-tracing.mount \
      sys-fs-fuse-connections.mount dev-hugepages.mount dev-mqueue.mount \
      systemd-firstboot.service dnf-makecache.timer; do \
      ln -sf /dev/null "$u"; done \
 && ln -sf /usr/lib/systemd/system/multi-user.target default.target \
 && systemctl enable sshd crond && systemctl disable firewalld
# Simulated hardware: LVM, SELinux, disks and BIOS (see README, "What is simulated").
COPY files/node/sbin/       /usr/local/sbin/
COPY files/node/python/     /usr/lib/python3.9/site-packages/
COPY files/node/entrypoint.sh /usr/local/lib/lab/entrypoint.sh
COPY files/ssh/id_lab.pub   /home/greg/.ssh/authorized_keys
RUN cd /usr/local/sbin && chmod 0755 lab-* \
 && for c in lvm lvs vgs pvs lvcreate lvremove lvextend lvreduce lvresize lvchange lvdisplay \
             vgcreate vgremove vgdisplay vgextend vgchange vgscan pvcreate pvremove pvdisplay pvscan lvscan; do ln -sf lab-lvm $c; done \
 && for c in getenforce setenforce sestatus selinuxenabled restorecon; do ln -sf lab-selinux $c; done \
 && for c in dmidecode lsblk grubby; do ln -sf lab-hw $c; done \
 && printf 'SELINUX=permissive\nSELINUXTYPE=targeted\n' > /etc/selinux/config \
 && chmod 0755 /usr/local/lib/lab/entrypoint.sh \
 && chown -R greg:greg /home/greg/.ssh && chmod 0700 /home/greg/.ssh && chmod 0600 /home/greg/.ssh/authorized_keys \
 && useradd -m natasha \
 && rm -f /etc/yum.repos.d/*.repo
STOPSIGNAL SIGRTMIN+3
ENTRYPOINT ["/usr/local/lib/lab/entrypoint.sh"]

# node1 (dev) already runs a web server and has the webdev group, as in the exam.
FROM base AS httpd-rpms
RUN mkdir /rpms && dnf -y install 'dnf-command(download)' && dnf -y download --resolve --destdir /rpms httpd

FROM node AS node-dev
COPY --from=httpd-rpms /rpms /tmp/rpms
RUN dnf -y --disablerepo='*' install /tmp/rpms/*.rpm && rm -rf /tmp/rpms \
 && systemctl enable httpd && groupadd webdev

# --------------------------------------------------------------- control node
FROM base AS control
RUN dnf -y install --allowerasing python3-pip bash-completion man-db tree nano git openssl && dnf clean all
# ansible-navigator is prepared here, but you still install the RPM in task 1.
COPY files/control/navigator-requirements.txt /tmp/req.txt
RUN python3 -m venv /opt/ansible-navigator \
 && /opt/ansible-navigator/bin/pip install --no-cache-dir --only-binary :all: -r /tmp/req.txt \
 && rm /tmp/req.txt /etc/yum.repos.d/*.repo
COPY files/control/lab.repo         /etc/yum.repos.d/lab.repo
COPY files/control/bin/             /usr/local/bin/
COPY files/control/lib/             /usr/local/lib/lab/
COPY EXAM.md                        /usr/local/lib/lab/EXAM.md
COPY solutions/                     /opt/lab-solutions/
COPY files/ssh/id_lab               /home/greg/.ssh/id_ed25519
COPY files/ssh/id_lab.pub           /home/greg/.ssh/id_ed25519.pub
COPY files/ssh/id_lab               /usr/local/lib/lab/id_grader
COPY files/ssh/known_hosts          /etc/ssh/ssh_known_hosts
RUN chmod 0755 /usr/local/bin/* /usr/local/lib/lab/entrypoint.sh \
 && chown -R greg:greg /home/greg /usr/local/lib/lab/id_grader \
 && chmod 0700 /home/greg/.ssh && chmod 0600 /home/greg/.ssh/id_ed25519 /usr/local/lib/lab/id_grader \
 && chmod -R go-rwx /opt/lab-solutions \
 && mkdir -p /home/greg/ansible && chown greg:greg /home/greg/ansible \
 && rm -f /run/nologin /var/run/nologin
WORKDIR /home/greg
ENTRYPOINT ["/usr/local/lib/lab/entrypoint.sh"]
