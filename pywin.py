"""

    Helper functions for windows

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

import os


def get_local_drives():
    # hack that doesn't require win32api
    for drive in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        if os.path.exists(drive + ":\\"):
            yield drive + ":\\"


def find_path(path, drives=None):
    """Find a path that exists on a list of drives"""
	
    if drives is None:
        drives = get_local_drives()
	
    for drive in drives:
        path2 = os.path.join(drive, path)
        if os.path.exists(path2):
            return path2
    
    raise Exception("Path '%s' not found" % path)
