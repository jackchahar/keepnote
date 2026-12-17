"""

    KeepNote
    Python prompt extension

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


# python imports
import gettext
import time
import os
import sys
_ = gettext.gettext


# keepnote imports
import keepnote
from keepnote.gui import extension


# gtk imports
try:
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk

    from keepnote.gui import dialog_app_options

except (ImportError, ValueError):
    # do not fail on gtk import error,
    # extension should be usable for non-graphical uses
    Gtk = None


if os.path.dirname(__file__) not in sys.path:
    sys.path.append(os.path.dirname(__file__))
import dialog_python


class Extension (extension.Extension):

    def __init__(self, app):
        """Initialize extension"""
        
        extension.Extension.__init__(self, app)


    def get_depends(self):
        return [("keepnote", ">=", (0, 7, 1))]

        
    #================================
    # UI setup

    def on_add_ui(self, window):

        # add menu options
        self.add_action(window, "Python Prompt...", "Python Prompt...",
                        lambda w: self.on_python_prompt(window))

        self.add_ui(window,
                """
                <ui>
                <menubar name="main_menu_bar">
                   <menu action="Tools">
                      <placeholder name="Extensions">
                        <menuitem action="Python Prompt..."/>
                      </placeholder>
                   </menu>
                </menubar>
                </ui>
                """)


    #================================
    # actions


    def on_python_prompt(self, window):

        dialog = dialog_python.PythonDialog(window)
        dialog.show()
