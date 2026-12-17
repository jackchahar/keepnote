"""

    KeepNote
    Drag Drop Testing Dialog

"""

#
#  KeepNote
#  Rewritten and modernized for Python 3 & GTK 3 by Jack Chahar jackchahar59@gmail.com (December 2026),
#  based on original KeepNote.
#  Copyright (c) 2026 Jack Chahar <jackchahar59@gmail.com>
#  Original KeepNote Copyright (c) 2008-2009 Matt Rasmussen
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
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk


def parse_utf(text):
    # TODO: lookup the standard way to do this
    if isinstance(text, str):
        return text

    if (text[:2] in (b'\xff\xfe', b'\xfe\xff') or
            (len(text) > 1 and text[1:2] == b'\x00') or
            (len(text) > 3 and text[3:4] == b'\x00')):
        return text.decode("utf-16")
    else:
        return text.decode("utf-8")


class DragDropTestDialog (object):
    """Drag and drop testing dialog"""

    def __init__(self, main_window):
        self.main_window = main_window

    def on_drag_and_drop_test(self):
        self.drag_win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        self.drag_win.connect(
            "delete-event", lambda d, r: self.drag_win.destroy())
        self.drag_win.drag_dest_set(0, [], Gdk.DragAction.DEFAULT)

        self.drag_win.set_default_size(400, 400)
        vbox = Gtk.VBox(homogeneous=False, spacing=0)
        self.drag_win.add(vbox)

        self.drag_win.mime = Gtk.TextView()
        vbox.pack_start(self.drag_win.mime, False, True, 0)

        self.drag_win.editor = Gtk.TextView()
        self.drag_win.editor.connect(
            "drag-motion", self.on_drag_and_drop_test_motion)
        self.drag_win.editor.connect(
            "drag-data-received", self.on_drag_and_drop_test_data)
        self.drag_win.editor.connect(
            "paste-clipboard", self.on_drag_and_drop_test_paste)
        self.drag_win.editor.set_wrap_mode(Gtk.WrapMode.WORD)

        sw = Gtk.ScrolledWindow()
        sw.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        sw.set_shadow_type(Gtk.ShadowType.IN)
        sw.add(self.drag_win.editor)
        vbox.pack_start(sw, True, True, 0)

        self.drag_win.show_all()

    def on_drag_and_drop_test_motion(self, textview, drag_context,
                                     x, y, timestamp):
        buf = self.drag_win.mime.get_buffer()
        target = buf.get_text(buf.get_start_iter(), buf.get_end_iter(), True)
        if target != "":
            textview.drag_dest_set_target_list(
                Gtk.TargetList.new([Gtk.TargetEntry.new(target, 0, 0)]))

    def on_drag_and_drop_test_data(self, textview, drag_context, x, y,
                                   selection_data, info, eventtime):
        textview.get_buffer().insert_at_cursor(
            "drag_context = " + str(drag_context.list_targets()) + "\n")
        textview.stop_emission_by_name("drag-data-received")

        data = selection_data.get_data()
        buf = textview.get_buffer()
        buf.insert_at_cursor("type(sel.data) = " +
                             str(type(data)) + "\n")
        buf.insert_at_cursor("sel.data = " +
                             repr(data)[:1000] + "\n")
        drag_context.finish(False, False, eventtime)

    def on_drag_and_drop_test_paste(self, textview):
        clipboard = self.main_window.get_clipboard(Gdk.SELECTION_CLIPBOARD)
        ok, targets = clipboard.wait_for_targets()
        textview.get_buffer().insert_at_cursor(
            "clipboard.targets = " + str(targets) + "\n")
        textview.stop_emission_by_name('paste-clipboard')

        buf = self.drag_win.mime.get_buffer()
        target = buf.get_text(buf.get_start_iter(), buf.get_end_iter(), True)
        if target != "":
            clipboard.request_contents(
                Gdk.Atom.intern(target, False),
                self.on_drag_and_drop_test_contents)

    def on_drag_and_drop_test_contents(self, clipboard, selection_data,
                                       data=None):
        buf = self.drag_win.editor.get_buffer()
        sel_data = selection_data.get_data()
        ok, targets = selection_data.get_targets()
        buf.insert_at_cursor("sel.targets = " +
                             repr(targets) + "\n")
        buf.insert_at_cursor("type(sel.data) = " + str(type(sel_data)) + "\n")
        print("sel.data = " + repr(sel_data)[:1000] + "\n")
        buf.insert_at_cursor("sel.data = " + repr(sel_data)[:5000] + "\n")
