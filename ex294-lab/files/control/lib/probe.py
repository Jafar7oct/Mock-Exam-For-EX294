"""Runs as root on a managed node and prints its end state as JSON."""
import configparser, glob, json, os, re, stat, subprocess, sys, warnings
warnings.simplefilter("ignore")


def sh(c, t=60):
    try:
        p = subprocess.run(c, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=t,
                           env=dict(os.environ, LC_ALL="C", PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"))
        return p.returncode, p.stdout.decode(errors="replace").strip()
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def read(p):
    try:
        return open(p).read()
    except OSError:
        return None


r = {}
repos = {}
for f in glob.glob("/etc/yum.repos.d/*.repo"):
    c = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        c.read(f)
        for s in c.sections():
            repos[s] = dict(c[s])
    except configparser.Error:
        pass
r["repos"] = repos
r["pkgs"] = {p: sh("rpm -q " + p)[0] == 0 for p in ("php", "mariadb", "httpd", "rpm-build", "redhat-rpm-config", "haproxy")}
r["check_update"] = sh("dnf -q check-update", 240)[0] if "dev" in sys.argv else None
r["selinux_cfg"] = read("/etc/selinux/config")
r["getenforce"] = sh("getenforce")[1]
r["svc"] = {s: [sh("systemctl is-active " + s)[1], sh("systemctl is-enabled " + s)[1]] for s in ("httpd", "firewalld", "haproxy")}
r["fw_run"] = sh("firewall-cmd --list-services")[1].split() + sh("firewall-cmd --list-ports")[1].split()
r["fw_perm"] = sh("firewall-cmd --permanent --list-services")[1].split() + sh("firewall-cmd --permanent --list-ports")[1].split()
r["index"] = read("/var/www/html/index.html")
r["vg"] = sh("vgs research")[0] == 0
rc, out = sh("lvs --noheadings --nosuffix --units m -o lv_size,vg_extent_size --separator , research/data")
r["lv"] = [float(x) for x in out.split(",")] if rc == 0 else None
r["lvfs"] = sh("blkid -p -o value -s TYPE /dev/research/data")[1] if rc == 0 else None
r["lvmount"] = "research" in (read("/proc/mounts") or "") or "research" in (read("/etc/fstab") or "")
r["myhosts"] = read("/etc/myhosts")
r["issue"] = read("/etc/issue")
try:
    st = os.stat("/webdev")
    import grp, pwd
    r["webdev"] = {"mode": oct(stat.S_IMODE(st.st_mode))[2:], "group": grp.getgrgid(st.st_gid).gr_name, "dir": stat.S_ISDIR(st.st_mode)}
except (OSError, KeyError):
    r["webdev"] = None
try:
    r["weblink"] = os.path.realpath("/var/www/html/webdev") if os.path.islink("/var/www/html/webdev") else None
except OSError:
    r["weblink"] = None
r["webindex"] = read("/webdev/index.html")
try:
    r["weblabel"] = os.getxattr("/webdev/index.html", "security.selinux").rstrip(b"\0").decode()
except OSError:
    r["weblabel"] = None
r["hw"] = read("/root/hwreport.txt")
r["mem"] = int(re.search(r"MemTotal:\s+(\d+)", read("/proc/meminfo")).group(1)) // 1024
env = dict(l.split("=", 1) for l in (read("/run/lab/node.env") or "").split())
r["vda"], r["vdb"] = int(env.get("VDA_GB", 0)), int(env.get("VDB_GB", 0))
import crypt
users = {}
shadow = {l.split(":")[0]: l.rstrip("\n").split(":") for l in open("/etc/shadow")}
for u, pw in (("bob", "Imadev"), ("fred", "Imadev"), ("sally", "Imamgr")):
    if u in shadow:
        h = shadow[u][1]
        users[u] = {"groups": sh("id -nG " + u)[1].split(), "sha512": h.startswith("$6$"), "max": shadow[u][4],
                    "pw": h.startswith("$") and crypt.crypt(pw, h) == h}
r["users"] = users
r["cron"] = sh("crontab -l -u natasha")[1]
print("@@JSON@@" + json.dumps(r))
