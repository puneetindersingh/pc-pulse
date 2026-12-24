#!/usr/bin/env python3
"""Check for updates button. Copied into the applet by install.sh only, so copies
from Cinnamon Spices do not have it: System Settings > Applets updates those.

Goes online only when asked: check() reads the version on GitHub, install()
downloads the same archive as the install line in the README and runs its
install.sh, which keeps all settings.
"""
import io
import json
import os
import subprocess
import tarfile
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UUID = "pc-pulse@puneet"
REPO = "puneetindersingh/pc-pulse"
VERSION_URL = "https://raw.githubusercontent.com/%s/main/%s/files/%s/metadata.json" % (REPO, UUID, UUID)
ARCHIVE_URL = "https://github.com/%s/archive/refs/heads/main.tar.gz" % REPO


def _get(url, timeout):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "pc-pulse"}), timeout=timeout) as r:
        return r.read()


def number(version):
    return tuple(int(p) for p in version.split("."))


def installed():
    with open(os.path.join(HERE, "metadata.json")) as f:
        return json.load(f)["version"]


def check():
    """The newer version on GitHub, or None when this one is current."""
    latest = json.loads(_get(VERSION_URL, 12))["version"]
    return latest if number(latest) > number(installed()) else None


def install():
    """Download and install; returns the version now installed."""
    data = _get(ARCHIVE_URL, 60)
    with tempfile.TemporaryDirectory(prefix="pc-pulse-") as tmp:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            tar.extractall(tmp, filter="data")
        script = os.path.join(tmp, os.listdir(tmp)[0], "install.sh")
        r = subprocess.run(["sh", script], capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise OSError((r.stderr or r.stdout).strip()[-300:] or "install.sh failed")
    return installed()
