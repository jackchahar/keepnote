
# pygtk imports
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gdk
from gi.repository import Gtk


class PopupWindow (Gtk.Window):
    """A customizable popup window"""

    def __init__(self, parent):
        Gtk.Window.__init__(self, type=Gtk.WindowType.POPUP)
        self.set_type_hint(Gdk.WindowTypeHint.MENU)
        self.set_transient_for(parent.get_toplevel())
        self.set_can_focus(True)
        self.add_events(Gdk.EventMask.KEY_PRESS_MASK |
                        Gdk.EventMask.KEY_RELEASE_MASK)

        self._parent = parent
        self._parent.get_toplevel().connect("configure-event",
                                            self._on_configure_event)

        # coordinates of popup
        self._x = 0
        self._y = 0
        self._y2 = 0

    def _on_configure_event(self, widget, event):
        self.move_on_parent(self._x, self._y, self._y2)

    def move_on_parent(self, x, y, y2):
        """Move popup relative to parent widget"""

        win = self._parent.get_parent_window()
        if win is None:
            return

        # remember coordinates
        self._x = x
        self._y = y
        self._y2 = y2

        # get screen dimensions
        screen = self.get_screen() or Gdk.Screen.get_default()
        screenh = screen.get_height()

        # account for window
        origin = win.get_origin()
        wx, wy = origin[-2], origin[-1]
        x3 = wx
        y3 = wy

        # account for widget
        rect = self._parent.get_allocation()
        x3 += rect.x
        y3 += rect.y

        # get size of popup
        pref = self.get_child().get_preferred_size()[1]
        w, h = pref.width, pref.height
        if w > 0 and h > 0:
            self.resize(w, h)

        # perform move
        if y + y3 + h < screenh:
            # drop down
            self.move(x + x3, y + y3)
        else:
            # drop up
            self.move(x + x3, y2 + y3 - h)
