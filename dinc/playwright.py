"""Making sure the browser container and Open WebUI agree on Playwright's version.

Open WebUI talks to the browser in the `playwright` container over a websocket,
and the two only speak the same version of that protocol. The browser's version
is pinned in docker-compose.yml, but Open WebUI's comes with its image, which
tracks `:main` and changes whenever you update. The day it does, every web page
fetch starts failing, so Update asks the running container what it has and warns
if the two have drifted apart.
"""

import re

from . import compose, paths, ui

SERVICE = "openwebui"

# Runs in the Open WebUI container: the version of the Playwright client it ships.
_SCRIPT = "import importlib.metadata as m; print(m.version('playwright'))"

# The version the browser container serves, taken from the command in
# docker-compose.yml ("npx -y playwright@1.60.0 run-server ..."). The image tag
# is the fallback, in case that line has been rewritten.
_PINNED = re.compile(r"playwright@(\d+\.\d+\.\d+)")
_TAG = re.compile(r"playwright:v(\d+\.\d+\.\d+)")


def pinned_version():
    """The Playwright version docker-compose.yml runs the browser with, or None
    if it can't be read from the file."""
    try:
        text = paths.COMPOSE_FILE.read_text(encoding="utf-8")
    except OSError:
        return None
    match = _PINNED.search(text) or _TAG.search(text)
    return match.group(1) if match else None


def installed_version():
    """The Playwright version inside the Open WebUI container, or None if it
    can't be asked (container not running, or the image doesn't ship it)."""
    try:
        return compose.exec_python(SERVICE, _SCRIPT).strip().splitlines()[-1].strip()
    except (compose.ComposeError, IndexError):
        return None


def check():
    """Warn if Open WebUI's Playwright and the browser container's don't match.
    Returns True when they match or when there's nothing to compare."""
    installed = installed_version()
    if installed is None:
        # Container may still be starting. Give it a minute, then give up
        # quietly rather than hold up an update over a check.
        try:
            compose.wait_for_openwebui(timeout=60)
        except compose.ComposeError:
            return True
        installed = installed_version()

    pinned = pinned_version()
    if not pinned or not installed or pinned == installed:
        return True

    ui.warn(f"Open WebUI's Playwright is {installed}, but the browser container is {pinned}.")
    ui.warn("Web page fetching fails until they match. In the playwright service of")
    ui.warn(f"docker-compose.yml, use mcr.microsoft.com/playwright:v{installed}-noble and "
            f"playwright@{installed},")
    ui.warn("then run `docker compose up -d`. (The README has this under web page fetching.)")
    return False
