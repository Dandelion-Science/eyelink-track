"""Temporary bug-fixes awaiting an upstream fix."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Any


# https://github.com/sphinx-gallery/sphinx-gallery/issues/1112
class WrapStdOut:
    """Dynamically wrap to sys.stdout.

    This makes packages that monkey-patch sys.stdout (e.g.doctest, sphinx-gallery) work
    properly.
    """

    def __getattr__(self, name: str) -> Any:  # noqa: D105
        # Even more ridiculous than this class, this must be sys.stdout (not
        # just stdout) in order for this to work (tested on OSX and Linux).
        if hasattr(sys.stdout, name):
            return getattr(sys.stdout, name)
        else:
            raise AttributeError(f"'file' object has not attribute '{name}'.")


# pyglet 1.5 moves a full-screen window onto its screen with XMoveResizeWindow but
# without USPosition in WM_NORMAL_HINTS, so a window manager free to place it (KWin, on
# Wayland or X11) puts it on the active monitor instead of the requested one.
def place_fullscreen_on_screen() -> None:
    """Make pyglet's full-screen X11 windows open on their requested screen.

    Patches :class:`pyglet.window.xlib.XlibWindow` once; a no-op off X11.
    """
    if not sys.platform.startswith("linux"):
        return
    from ctypes import byref

    from pyglet.libs.x11 import xlib
    from pyglet.window.xlib import XlibWindow

    if getattr(XlibWindow, "_eyelink_track_placed", False):
        return
    create = XlibWindow._create

    def _create(self) -> None:
        create(self)
        if self._fullscreen:
            hints = xlib.XAllocSizeHints().contents
            hints.flags = xlib.USPosition | xlib.PPosition
            hints.x, hints.y = self.screen.x, self.screen.y
            xlib.XSetWMNormalHints(self._x_display, self._window, byref(hints))

    XlibWindow._create = _create
    XlibWindow._eyelink_track_placed = True
