"""

    KeepNote
    Safely write to a tempfile before replacing previous file.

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

import builtins
import os
import sys
import tempfile


def open(filename, mode="r", tmp=None, codec=None):
    """
    Opens a file that writes to a temp location and replaces existing file
    on close.

    filename -- filename to open
    mode     -- write mode (default: 'w')
    tmp      -- specify tempfile
    codec    -- preferred encoding
    """
    return SafeFile(filename, mode, tmp, codec=codec)


class SafeFile (object):

    def __init__(self, filename, mode="r", tmp=None, codec=None):
        """
        filename -- filename to open
        mode     -- write mode (default: 'w')
        tmp      -- specify tempfile
        codec    -- preferred encoding
        """

        # set tempfile
        if "w" in mode and tmp is None:
            parent_dir = os.path.dirname(os.path.abspath(filename)) or "."
            f, tmp = tempfile.mkstemp(".tmp", os.path.basename(filename) + "_",
                                      dir=parent_dir)
            os.close(f)

        self._tmp = tmp
        self._filename = filename
        target = self._tmp if self._tmp else filename

        # In Python 3, if a text codec is requested, open in text mode with
        # newline="" so line endings are preserved identically across platforms.
        if codec is not None:
            text_mode = mode.replace("b", "")
            self._file = builtins.open(target, text_mode, encoding=codec,
                                       newline="")
        elif "b" in mode:
            self._file = builtins.open(target, mode)
        else:
            self._file = builtins.open(target, mode, encoding="utf-8")

    def __getattr__(self, name):
        return getattr(self._file, name)

    def __iter__(self):
        return iter(self._file)

    def __next__(self):
        return next(self._file)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.discard()
        else:
            self.close()
        return False

    def close(self):
        """Closes file and moves temp file to final location"""
        try:
            self._file.flush()
            os.fsync(self._file.fileno())
        except Exception:
            pass
        self._file.close()

        if self._tmp:
            os.replace(self._tmp, self._filename)
            self._tmp = None

    def discard(self):
        """
        Close and discard written data.

        Temp file does not replace existing file
        """

        self._file.close()

        if self._tmp:
            if os.path.exists(self._tmp):
                os.remove(self._tmp)
            self._tmp = None

    def get_tempfile(self):
        """Returns tempfile filename"""
        return self._tmp

