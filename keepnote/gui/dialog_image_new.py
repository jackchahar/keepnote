"""

    KeepNote
    Image Resize Dialog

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
from gi.repository import Gtk

# keepnote imports
import keepnote

_ = keepnote.translate


class NewImageDialog (object):
    """New Image dialog"""

    def __init__(self, main_window, app):
        self.main_window = main_window
        self.app = app

    def show(self):

        dialog = Gtk.Dialog(
            title=_("New Image"),
            parent=self.main_window,
            flags=Gtk.DialogFlags.MODAL | Gtk.DialogFlags.DESTROY_WITH_PARENT)
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.REJECT,
            Gtk.STOCK_OK, Gtk.ResponseType.ACCEPT)

        table = Gtk.Grid()
        table.set_row_spacing(2)
        table.set_column_spacing(2)
        dialog.get_content_area().pack_start(table, False, True, 0)

        label = Gtk.Label(label=_("format:"))
        table.attach(label, 0, 0, 1, 1)

        # make this a drop down
        self.width = Gtk.Entry()
        table.attach(self.width, 1, 0, 1, 1)

        label = Gtk.Label(label=_("width:"))
        table.attach(label, 0, 0, 1, 1)

        self.width = Gtk.Entry()
        table.attach(self.width, 1, 0, 1, 1)

        label = Gtk.Label(label=_("height:"))
        table.attach(label, 0, 0, 1, 1)

        self.width = Gtk.Entry()
        table.attach(self.width, 1, 0, 1, 1)

        table.show_all()
        dialog.run()

        dialog.destroy()
