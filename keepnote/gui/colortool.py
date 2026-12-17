"""

    KeepNote
    Color picker for the toolbar

"""

#
#  KeepNote
#  Rewritten and modernized for Python 3 & GTK 3 by Jack Chahar jackchahar59@gmail.com (December 2026),
#  based on original KeepNote.
#  Copyright (c) 2026 Jack Chahar <jackchahar59@gmail.com>
#  Original KeepNote Copyright (c) 2008-2011 Matt Rasmussen
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin St, Fifth Floor, Boston, MA 02110-1301, USA.
#

# pygtk imports
import cairo
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('PangoCairo', '1.0')
from gi.repository import Gtk, Gdk, GdkPixbuf, GObject, Pango, PangoCairo

# keepnote imports
import keepnote
_ = keepnote.translate


#=============================================================================
# constants

FONT_LETTER = "A"


DEFAULT_COLORS_FLOAT = [
    # lights
    (1, .6, .6),
    (1, .8, .6),
    (1, 1, .6),
    (.6, 1, .6),
    (.6, 1, 1),
    (.6, .6, 1),
    (1, .6, 1),

    # trues
    (1, 0, 0),
    (1, .64, 0),
    (1, 1, 0),
    (0, 1, 0),
    (0, 1, 1),
    (0, 0, 1),
    (1, 0, 1),

    # darks
    (.5, 0, 0),
    (.5, .32, 0),
    (.5, .5, 0),
    (0, .5, 0),
    (0, .5, .5),
    (0, 0, .5),
    (.5, 0, .5),

    # white, gray, black
    (1, 1, 1),
    (.9, .9, .9),
    (.75, .75, .75),
    (.5, .5, .5),
    (.25, .25, .25),
    (.1, .1, .1),
    (0, 0, 0),
]


#=============================================================================
# color conversions

def color_float_to_int8(color):
    return (int(255*color[0]), int(255*color[1]), int(255*color[2]))


def color_float_to_int16(color):
    return (int(65535*color[0]), int(65535*color[1]), int(65535*color[2]))


def color_int8_to_int16(color):
    return (256*color[0], 256*color[1], 256*color[2])


def color_int16_to_int8(color):
    return (color[0]//256, color[1]//256, color[2]//256)


def color_str_to_int8(colorstr):

    # "#AABBCC" ==> (170, 187, 204)
    return (int(colorstr[1:3], 16),
            int(colorstr[3:5], 16),
            int(colorstr[5:7], 16))


def color_str_to_int16(colorstr):

    # "#AABBCC" ==> (43520, 47872, 52224)
    return (int(colorstr[1:3], 16)*256,
            int(colorstr[3:5], 16)*256,
            int(colorstr[5:7], 16)*256)


def color_int16_to_str(color):
    return "#%02x%02x%02x" % (color[0]//256, color[1]//256, color[2]//256)


def color_int8_to_str(color):
    return "#%02x%02x%02x" % (color[0], color[1], color[2])


# convert to str
DEFAULT_COLORS = [color_int8_to_str(color_float_to_int8(color))
                  for color in DEFAULT_COLORS_FLOAT]


#=============================================================================
# color menus

def _parse_color_rgba(color, default=(0.0, 0.0, 0.0, 1.0)):
    if color is None:
        return default
    if isinstance(color, Gdk.RGBA):
        return (color.red, color.green, color.blue, color.alpha)
    if isinstance(color, Gdk.Color):
        return (color.red / 65535.0, color.green / 65535.0,
                color.blue / 65535.0, 1.0)
    rgba = Gdk.RGBA()
    if isinstance(color, str) and rgba.parse(color):
        return (rgba.red, rgba.green, rgba.blue, rgba.alpha)
    return default


class ColorTextImage (Gtk.Image):
    """Image widget that display a color box with and without text"""

    def __init__(self, width, height, letter, border=True):
        Gtk.Image.__init__(self)
        self.width = width
        self.height = height
        self.letter = letter
        self.border = border
        self.marginx = int((width - 10) / 2.0)
        self.marginy = - int((height - 12) / 2.0)
        self._fontdesc = Pango.FontDescription("sans bold 10")
        self.fg_color = None
        self.bg_color = None
        self._initialized = False

        self.connect("parent-set", self.on_parent_set)
        self.connect("draw", self.on_draw_event)

    def on_parent_set(self, widget, old_parent):
        self._initialized = False

    def on_draw_event(self, widget, cr):
        """Set up colors on draw"""
        if not self._initialized:
            self._initialized = True
            self.init_colors()
        return False

    def init_colors(self):
        style_ctx = self.get_style_context()
        if self.fg_color is None:
            self.fg_color = style_ctx.get_color(Gtk.StateFlags.NORMAL)
        if self.bg_color is None:
            self.bg_color = style_ctx.get_background_color(
                Gtk.StateFlags.NORMAL)
        self.refresh()

    def set_fg_color(self, color, refresh=True):
        """Set the color of the color chooser"""
        self.fg_color = color
        if refresh and self._initialized:
            self.refresh()

    def set_bg_color(self, color, refresh=True):
        """Set the color of the color chooser"""
        self.bg_color = color
        if refresh and self._initialized:
            self.refresh()

    def refresh(self):
        surface = cairo.ImageSurface(
            cairo.FORMAT_ARGB32, self.width, self.height)
        cr = cairo.Context(surface)

        bg = _parse_color_rgba(self.bg_color, (1.0, 1.0, 1.0, 1.0))
        cr.set_source_rgba(*bg)
        cr.rectangle(0, 0, self.width, self.height)
        cr.fill()

        if self.border:
            cr.set_source_rgba(0.0, 0.0, 0.0, 1.0)
            cr.set_line_width(1.0)
            cr.rectangle(0.5, 0.5, self.width - 1, self.height - 1)
            cr.stroke()

        if self.letter:
            fg = _parse_color_rgba(self.fg_color, (0.0, 0.0, 0.0, 1.0))
            cr.set_source_rgba(*fg)
            layout = PangoCairo.create_layout(cr)
            layout.set_text(FONT_LETTER, -1)
            layout.set_font_description(self._fontdesc)
            cr.move_to(self.marginx, max(0, self.marginy))
            PangoCairo.show_layout(cr, layout)

        pixbuf = Gdk.pixbuf_get_from_surface(
            surface, 0, 0, self.width, self.height)
        self.set_from_pixbuf(pixbuf)


class ColorMenu (Gtk.Menu):
    """Color picker menu"""

    def __init__(self, colors=DEFAULT_COLORS):
        Gtk.Menu.__init__(self)

        self.width = 7
        self.posi = 4
        self.posj = 0
        self.color_items = []

        no_color = Gtk.MenuItem.new_with_mnemonic("_Default Color")
        no_color.show()
        no_color.connect("activate", self.on_no_color)
        self.attach(no_color, 0, self.width, 0, 1)

        # new color
        new_color = Gtk.MenuItem.new_with_mnemonic("_New Color...")
        new_color.show()
        new_color.connect("activate", self.on_new_color)
        self.attach(new_color, 0, self.width, 1, 2)

        # separator
        item = Gtk.SeparatorMenuItem()
        item.show()
        self.attach(item, 0, self.width,  3, 4)

        # default colors
        self.set_colors(colors)

    def on_new_color(self, menu):
        """Callback for new color"""
        dialog = ColorSelectionDialog("Choose color")
        dialog.set_modal(True)
        dialog.set_transient_for(self.get_toplevel())  # TODO: does this work?
        dialog.set_colors(self.colors)

        response = dialog.run()

        if response == Gtk.ResponseType.OK:
            color = dialog.colorsel.get_current_color()
            color = color_int16_to_str((color.red, color.green, color.blue))
            self.set_colors(dialog.get_colors())

            # add new color to pallete
            if color not in self.colors:
                self.colors.append(color)
                self.append_color(color)

            self.emit("set-colors", self.colors)
            self.emit("set-color", color)

        dialog.destroy()

    def on_no_color(self, menu):
        """Callback for no color"""
        self.emit("set-color", None)

    def on_grab_color(self, menu):
        pass
        # TODO: complete

    def clear_colors(self):
        """Clears color pallete"""
        children = set(self.get_children())
        for item in reversed(self.color_items):
            if item in children:
                self.remove(item)
        self.posi = 4
        self.posj = 0
        self.color_items = []
        self.colors = []

    def set_colors(self, colors):
        """Sets color pallete"""
        self.clear_colors()

        self.colors = list(colors)
        for color in self.colors:
            self.append_color(color, False)

        # TODO: add check for visible
        # make change visible
        self.unrealize()
        self.realize()

    def get_colors(self):
        """Returns color pallete"""
        return self.colors

    def append_color(self, color, refresh=True):
        """Appends color to menu"""
        self.add_color(self.posi, self.posj, color, refresh=refresh)
        self.posj += 1
        if self.posj >= self.width:
            self.posj = 0
            self.posi += 1

    def add_color(self, i, j, color, refresh=True):
        """Add color to location in the menu"""
        if refresh:
            self.unrealize()

        child = Gtk.MenuItem()
        img = ColorTextImage(15, 15, False)
        img.set_bg_color(color)
        img.init_colors()
        img.show()
        child.add(img)
        child.show()
        child.connect("activate", lambda w: self.emit("set-color", color))
        self.attach(child, j, j+1, i, i+1)
        self.color_items.append(child)

        if refresh:
            self.realize()


GObject.type_register(ColorMenu)
GObject.signal_new("set-color", ColorMenu, GObject.SignalFlags.RUN_LAST,
                   GObject.TYPE_NONE, (object,))
GObject.signal_new("set-colors", ColorMenu, GObject.SignalFlags.RUN_LAST,
                   GObject.TYPE_NONE, (object,))
GObject.signal_new("get-colors", ColorMenu, GObject.SignalFlags.RUN_LAST,
                   GObject.TYPE_NONE, (object,))


#=============================================================================
# color selection ToolBarItem


class ColorTool (Gtk.MenuToolButton):
    """Abstract base class for a ColorTool"""

    def __init__(self, icon, default):
        Gtk.MenuToolButton.__init__(self, icon_widget=icon, label="")
        self.icon = icon
        self.color = None
        self.colors = DEFAULT_COLORS
        self.default = default
        self.default_set = True

        # menu
        self.menu = ColorMenu([])
        self.menu.connect("set-color", self.on_set_color)
        self.menu.connect("set-colors", self.on_set_colors)
        self.set_menu(self.menu)

        self.connect("clicked", self.use_color)
        self.connect("show-menu", self.on_show_menu)

    def on_set_color(self, menu, color):
        """Callback from menu when color is set"""
        raise Exception("unimplemented")

    def on_set_colors(self, menu, color):
        """Callback from menu when pallete is set"""
        self.colors = list(self.menu.get_colors())
        self.emit("set-colors", self.colors)

    def set_colors(self, colors):
        """Sets pallete"""
        self.colors = list(colors)
        self.menu.set_colors(colors)

    def get_colors(self):
        return self.colors

    def use_color(self, menu):
        """Callback for when button is clicked"""
        self.emit("set-color", self.color)

    def set_default(self, color):
        """Set default color"""
        self.default = color
        if self.default_set:
            self.icon.set_fg_color(self.default)

    def on_show_menu(self, widget):
        """Callback for when menu is displayed"""
        self.emit("get-colors")
        self.menu.set_colors(self.colors)


GObject.type_register(ColorTool)
GObject.signal_new("set-color", ColorTool, GObject.SignalFlags.RUN_LAST,
                   GObject.TYPE_NONE, (object,))
GObject.signal_new("set-colors", ColorTool, GObject.SignalFlags.RUN_LAST,
                   GObject.TYPE_NONE, (object,))
GObject.signal_new("get-colors", ColorTool, GObject.SignalFlags.RUN_LAST,
                   GObject.TYPE_NONE, ())


class FgColorTool (ColorTool):
    """ToolItem for choosing the foreground color"""

    def __init__(self, width, height, default):
        self.icon = ColorTextImage(width, height, True, True)
        self.icon.set_fg_color(default)
        self.icon.set_bg_color("#ffffff")
        self.icon.init_colors()
        ColorTool.__init__(self, self.icon, default)

    def on_set_color(self, menu, color):
        """Callback from menu"""
        if color is None:
            self.default_set = True
            self.icon.set_fg_color(self.default)
        else:
            self.default_set = False
            self.icon.set_fg_color(color)

        self.color = color
        self.emit("set-color", color)


class BgColorTool (ColorTool):
    """ToolItem for choosing the backgroundground color"""

    def __init__(self, width, height, default):
        self.icon = ColorTextImage(width, height, False, True)
        self.icon.set_bg_color(default)
        self.icon.init_colors()
        ColorTool.__init__(self, self.icon, default)

    def on_set_color(self, menu, color):
        """Callback from menu"""
        if color is None:
            self.default_set = True
            self.icon.set_bg_color(self.default)
        else:
            self.default_set = False
            self.icon.set_bg_color(color)

        self.color = color
        self.emit("set-color", color)


#=============================================================================
# color selection dialog and pallete


class ColorSelectionDialog (Gtk.ColorSelectionDialog):

    def __init__(self, title="Choose color"):
        Gtk.ColorSelectionDialog.__init__(self, title=title)
        self.colorsel = self.get_color_selection()
        self.colorsel.set_has_opacity_control(False)

        # hide default gtk pallete
        self.colorsel.set_has_palette(False)

        children0 = self.colorsel.get_children()
        if (len(children0) > 0 and hasattr(children0[0], "get_children") and
                len(children0[0].get_children()) > 1):
            vbox = children0[0].get_children()[1]
        else:
            vbox = self.get_content_area()

        # label
        label = Gtk.Label(label=_("Pallete:"))
        label.set_alignment(0, .5)
        label.show()
        vbox.pack_start(label, expand=False, fill=True, padding=0)

        # pallete
        self.pallete = ColorPallete(DEFAULT_COLORS)
        self.pallete.connect("pick-color", self.on_pick_pallete_color)
        self.pallete.show()
        vbox.pack_start(self.pallete, expand=False, fill=True, padding=0)

        # pallete buttons
        hbox = Gtk.HButtonBox()
        hbox.show()
        vbox.pack_start(hbox, expand=False, fill=True, padding=0)

        # new color
        button = Gtk.Button.new_from_stock(Gtk.STOCK_NEW)
        button.set_relief(Gtk.ReliefStyle.NONE)
        button.connect("clicked", self.on_new_color)
        button.show()
        hbox.pack_start(button, expand=False, fill=False, padding=0)

        # delete color
        button = Gtk.Button.new_from_stock(Gtk.STOCK_DELETE)
        button.set_relief(Gtk.ReliefStyle.NONE)
        button.connect("clicked", self.on_delete_color)
        button.show()
        hbox.pack_start(button, expand=False, fill=False, padding=0)

        # reset colors
        button = Gtk.Button.new_with_mnemonic("_Reset")
        img = Gtk.Image.new_from_stock(Gtk.STOCK_UNDO, Gtk.IconSize.BUTTON)
        button.set_image(img)
        button.set_relief(Gtk.ReliefStyle.NONE)
        button.connect("clicked", self.on_reset_colors)
        button.show()
        hbox.pack_start(button, expand=False, fill=False, padding=0)

        # colorsel signals
        def func(w):
            color = self.colorsel.get_current_color()
            self.pallete.set_color(
                color_int16_to_str((color.red, color.green, color.blue)))
        self.colorsel.connect("color-changed", func)

    def set_colors(self, colors):
        """Set pallete colors"""
        self.pallete.set_colors(colors)

    def get_colors(self):
        """Get pallete colors"""
        return self.pallete.get_colors()

    def on_pick_pallete_color(self, widget, color):
        res = Gdk.color_parse(color)
        col = res[1] if isinstance(res, tuple) else res
        self.colorsel.set_current_color(col)

    def on_new_color(self, widget):
        color = self.colorsel.get_current_color()
        self.pallete.new_color(
            color_int16_to_str((color.red, color.green, color.blue)))

    def on_delete_color(self, widget):
        self.pallete.remove_selected()

    def on_reset_colors(self, widget):
        self.pallete.set_colors(DEFAULT_COLORS)


class ColorPallete (Gtk.IconView):
    def __init__(self, colors=DEFAULT_COLORS, nrows=1, ncols=7):
        Gtk.IconView.__init__(self)
        self._model = Gtk.ListStore(GdkPixbuf.Pixbuf, object)
        self._cell_size = [30, 20]

        self.set_model(self._model)
        self.set_reorderable(True)
        self.set_property("columns", 7)
        self.set_property("spacing", 0)
        self.set_property("column-spacing", 0)
        self.set_property("row-spacing", 0)
        self.set_property("item-padding", 1)
        self.set_property("margin", 1)
        self.set_pixbuf_column(0)

        self.connect("selection-changed", self._on_selection_changed)

        self.set_colors(colors)

    def clear_colors(self):
        """Clears all colors from pallete"""
        self._model.clear()

    def set_colors(self, colors):
        """Sets colors in pallete"""
        self.clear_colors()
        for color in colors:
            self.append_color(color)

    def get_colors(self):
        """Returns colors in pallete"""
        colors = []
        self._model.foreach(
            lambda m, p, i: colors.append(m.get_value(i, 1)))
        return colors

    def append_color(self, color):
        """Append color to pallete"""
        width, height = self._cell_size

        # make pixbuf
        pixbuf = GdkPixbuf.Pixbuf.new(
            GdkPixbuf.Colorspace.RGB, False, 8, width, height)
        self._draw_color(pixbuf, color, 0, 0, width, height)

        self._model.append([pixbuf, color])

    def remove_selected(self):
        """Remove selected color"""
        for path in self.get_selected_items():
            self._model.remove(self._model.get_iter(path))

    def new_color(self, color):
        """Adds a new color"""
        self.append_color(color)
        n = self._model.iter_n_children(None)
        self.select_path(Gtk.TreePath(n - 1))

    def set_color(self, color):
        """Sets the color of the selected cell"""
        width, height = self._cell_size

        it = self._get_selected_iter()
        if it:
            pixbuf = self._model.get_value(it, 0)
            self._draw_color(pixbuf, color, 0, 0, width, height)
            self._model.set_value(it, 1, color)

    def _get_selected_iter(self):
        """Returns the selected cell (TreeIter)"""
        for path in self.get_selected_items():
            return self._model.get_iter(path)
        return None

    def _on_selection_changed(self, view):
        """Callback for when selection changes"""
        it = self._get_selected_iter()
        if it:
            color = self._model.get_value(it, 1)
            self.emit("pick-color", color)

    def _draw_color(self, pixbuf, color, x, y, width, height):
        """Draws a color cell"""
        surface = cairo.ImageSurface(cairo.FORMAT_RGB24, width, height)
        cr = cairo.Context(surface)

        r, g, b, a = _parse_color_rgba(color, (1.0, 1.0, 1.0, 1.0))
        cr.set_source_rgb(r, g, b)
        cr.rectangle(0, 0, width, height)
        cr.fill()

        cr.set_source_rgb(0.0, 0.0, 0.0)
        cr.set_line_width(1.0)
        cr.rectangle(0.5, 0.5, width - 1, height - 1)
        cr.stroke()

        rendered = Gdk.pixbuf_get_from_surface(surface, 0, 0, width, height)
        if rendered is not None:
            rendered.copy_area(0, 0, width, height, pixbuf, 0, 0)


GObject.type_register(ColorPallete)
GObject.signal_new("pick-color", ColorPallete, GObject.SignalFlags.RUN_LAST,
                   GObject.TYPE_NONE, (object,))
