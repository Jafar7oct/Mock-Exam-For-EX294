"""Loaded by lab.pth. Points the Python selinux bindings at the lab simulation and,
only when the kernel lacks nftables support, stops firewalld loading its rules."""
import os, sys

TARGETS = ("selinux", "ansible.module_utils.compat.selinux", "firewall.core.nftables")


def _patch(mod):
    if mod.__name__ == "firewall.core.nftables":
        if os.path.exists("/etc/lab/fw-nokernel"):
            mod.nftables.set_rules = lambda self, rules, log_denied: None
        return
    import lab_selinux
    for n in lab_selinux.API:
        setattr(mod, n, getattr(lab_selinux, n))


class _Loader:
    def __init__(self, inner):
        self.inner = inner

    def __getattr__(self, n):
        return getattr(self.inner, n)

    def load_module(self, name):
        mod = self.inner.load_module(name)
        _patch(mod)
        return mod


class _ExecLoader(_Loader):
    def create_module(self, spec):
        return self.inner.create_module(spec)

    def exec_module(self, mod):
        self.inner.exec_module(mod)
        _patch(mod)


class _Finder:
    busy = False

    def find_spec(self, name, path=None, target=None):
        if name not in TARGETS or self.busy:
            return None
        import importlib.util
        self.busy = True
        try:
            for f in sys.meta_path:
                if f is self or not hasattr(f, "find_spec"):
                    continue
                spec = f.find_spec(name, path, target)
                if spec is not None and spec.loader is not None:
                    cls = _ExecLoader if hasattr(spec.loader, "exec_module") else _Loader
                    spec.loader = cls(spec.loader)
                    return spec
        finally:
            self.busy = False
        return None


sys.meta_path.insert(0, _Finder())
