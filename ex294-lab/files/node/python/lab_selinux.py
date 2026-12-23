"""Simulated SELinux state for lab containers. Mirrors the libselinux calls that
Ansible uses, so playbooks behave as they would on a real node."""
import os, re

STATE = "/run/lab/selinux"
CONFIG = "/etc/selinux/config"
LOCAL = "/etc/selinux/targeted/contexts/files/file_contexts.local"
RULES = [
    (r"/var/www(/.*)?", "httpd_sys_content_t"), (r"/etc(/.*)?", "etc_t"),
    (r"/home/[^/]+(/.*)?", "user_home_t"), (r"/root(/.*)?", "admin_home_t"),
    (r"/tmp(/.*)?", "user_tmp_t"), (r"/usr(/.*)?", "usr_t"),
    (r"/var/log(/.*)?", "var_log_t"), (r"/var(/.*)?", "var_t"),
]


def config():
    mode, pol = "disabled", "targeted"
    try:
        for line in open(CONFIG):
            if line.startswith("SELINUX="):
                mode = line.split("=", 1)[1].strip().lower()
            elif line.startswith("SELINUXTYPE="):
                pol = line.split("=", 1)[1].strip()
    except OSError:
        pass
    return mode, pol


def _write(v):
    with open(STATE, "w") as f:
        f.write(str(v))


def boot():
    _write({"enforcing": 1, "permissive": 0}.get(config()[0], -1))


def runtime():
    try:
        return int(open(STATE).read())
    except (OSError, ValueError):
        return -1


def default_label(path):
    path = os.path.abspath(path)
    rules = list(RULES)
    try:
        for line in open(LOCAL):
            parts = line.split()
            if len(parts) >= 2 and not line.startswith("#") and parts[-1].count(":") >= 2:
                rules.insert(0, (parts[0], parts[-1].split(":")[2]))
    except OSError:
        pass
    for rx, t in rules:
        try:
            if re.fullmatch(rx, path):
                return "system_u:object_r:%s:s0" % t
        except re.error:
            continue
    return "system_u:object_r:default_t:s0"


def getlabel(path):
    try:
        return os.getxattr(path, "security.selinux", follow_symlinks=False).rstrip(b"\0").decode()
    except OSError:
        os.lstat(path)
        return "system_u:object_r:unlabeled_t:s0"


def setlabel(path, label):
    os.setxattr(path, "security.selinux", label.encode() + b"\0", follow_symlinks=False)


# --- names below match libselinux -------------------------------------------
def _s(p):
    return os.fsdecode(p) if isinstance(p, bytes) else p


def is_selinux_enabled():
    return 1 if runtime() >= 0 else 0


def is_selinux_mls_enabled():
    return is_selinux_enabled()


def security_getenforce():
    return 1 if runtime() == 1 else 0


def security_setenforce(v):
    _write(1 if v else 0)
    return 0


def security_policyvers():
    return 33


def selinux_getenforcemode():
    return [0, {"enforcing": 1, "permissive": 0}.get(config()[0], -1)]


def selinux_getpolicytype():
    return [0, config()[1]]


def lgetfilecon_raw(path):
    lab = getlabel(_s(path))
    return [len(lab), lab]


def lgetfilecon(path):
    return lgetfilecon_raw(path)


def lsetfilecon(path, ctx):
    setlabel(_s(path), _s(ctx))
    return 0


def matchpathcon(path, mode):
    return [0, default_label(_s(path))]


API = [n for n in dir() if n.startswith(("is_selinux", "security_", "selinux_get", "lget", "lset", "matchpath"))]
