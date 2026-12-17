"""
    KeepNote
    OrderDict module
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


class OrderDict (dict):
    """
    An ordered dict
    """

    def __init__(self, *args, **kargs):
        if len(args) > 0 and hasattr(args[0], "__next__"):
            dict.__init__(self)
            self._order = []
            for k, v in args[0]:
                self._order.append(k)
                dict.__setitem__(self, k, v)
        else:
            dict.__init__(self, *args, **kargs)
            self._order = list(dict.keys(self))

    # The following methods keep names in sync with dictionary keys
    def __setitem__(self, key, value):
        if key not in self:
            self._order.append(key)
        dict.__setitem__(self, key, value)

    def __delitem__(self, key):
        self._order.remove(key)
        dict.__delitem__(self, key)

    def update(self, dct):
        for key in dct:
            if key not in self:
                self._order.append(key)
        dict.update(self, dct)

    def setdefault(self, key, value):
        if key not in self:
            self._order.append(key)
        return dict.setdefault(self, key, value)

    def clear(self):
        self._order = []
        dict.clear(self)

    # keys are always sorted in order added
    def keys(self):
        return list(self._order)

    def iterkeys(self):
        return iter(self._order)

    def values(self):
        return [self[key] for key in self._order]

    def itervalues(self):
        for key in self._order:
            yield self[key]

    def items(self):
        return [(key, self[key]) for key in self._order]

    def iteritems(self):
        for key in self._order:
            yield (key, self[key])

    def __iter__(self):
        return iter(self._order)
