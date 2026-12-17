"""

    KeepNote
    Treemodel for treeview and listview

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
from gi.repository import GObject
from gi.repository import Gtk


def get_path_from_node(model, node, node_col):
    """
    Determine the path of a NoteBookNode 'node' in a Gtk.TreeModel 'model'
    """

    # NOTE: I must make no assumptions about the type of the model
    # I could change that if I make a wrapper around TreeSortModel

    if node is None:
        return ()

    # determine root set
    root_set = {}
    child = model.iter_children(None)
    i = 0
    while child is not None:
        root_set[model.get_value(child, node_col)] = i
        child = model.iter_next(child)
        i += 1

    # walk up parent path until root set
    node_path = []
    while node not in root_set:
        node_path.append(node)
        node = node.get_parent()
        if node is None:
            # node is not in the model (e.g. listview subset)
            return None

    # walk back down and record path
    path = [root_set[node]]
    it = model.get_iter(Gtk.TreePath(tuple(path)))
    for node in reversed(node_path):
        child = model.iter_children(it)
        i = 0

        while child is not None:
            if model.get_value(child, node_col) == node:
                path.append(i)
                it = child
                break
            child = model.iter_next(child)
            i += 1
        else:
            raise Exception("bad model")

    return tuple(path)


class TreeModelColumn (object):

    def __init__(self, name, datatype, attr=None, get=lambda node: ""):
        self.pos = None
        self.name = name
        self.type = datatype
        self.attr = attr
        self.get_value = get


def iter_children(model, it):
    """Iterate through the children of a row (it)"""

    node = model.iter_children(it)
    while node:
        yield node
        node = model.iter_next(node)


class BaseTreeModel (GObject.GObject, Gtk.TreeModel):
    """
    TreeModel that wraps a subset of a NoteBook

    The subset is defined by the self._roots list.
    """

    def __init__(self, roots=[]):
        GObject.GObject.__init__(self)

        self._stamp = 1
        self._id_to_node = {}
        self._node_to_id = {}
        self._next_id = 1

        self._notebook = None
        self._roots = []
        self._root_set = {}
        self._master_node = None
        self._nested = True

        self._columns = []
        self._columns_lookup = {}
        self._node_column = None

        self.set_root_nodes(roots)

        # add default node column
        self.append_column(TreeModelColumn("node", object,
                                           get=lambda node: node))
        self.set_node_column(self.get_column_by_name("node"))

    def set_notebook(self, notebook):
        """
        Set the notebook for this model
        A notebook must be set before any nodes can be added to the model
        """

        # unhook listeners for old notebook. if it exists
        if self._notebook is not None:
            self._notebook.node_changed.remove(self._on_node_changed)

        self._notebook = notebook

        # attach new listeners for new notebook, if it exists
        if self._notebook:
            self._notebook.node_changed.add(self._on_node_changed)

    #==========================
    # column manipulation

    def append_column(self, column):
        """Append a new column to the treemodel"""
        assert column.name not in self._columns_lookup

        column.pos = len(self._columns)
        self._columns.append(column)
        self._columns_lookup[column.name] = column

    def get_column(self, pos):
        """Returns a column from a particular position"""
        return self._columns[pos]

    def get_columns(self):
        """Returns list of columns in treemodel"""
        return self._columns

    def get_column_by_name(self, colname):
        """Returns a columns with the given name"""
        return self._columns_lookup.get(colname, None)

    def add_column(self, name, coltype, get):
        """Append column only if it does not already exist"""
        col = self.get_column_by_name(name)
        if col is None:
            col = TreeModelColumn(name, coltype, get=get)
            self.append_column(col)
        return col

    def get_node_column_pos(self):
        """Returns the column position containing node objects"""
        assert self._node_column is not None
        return self._node_column.pos

    def get_node_column(self):
        """Returns the columns that conatins nodes"""
        return self._node_column

    def set_node_column(self, col):
        """Set the column that contains nodes"""
        self._node_column = col

    def create_tree_iter(self, node):
        if node is None:
            return None
        nid = self._node_to_id.get(node)
        if nid is None:
            nid = self._next_id
            self._next_id += 1
            self._node_to_id[node] = nid
            self._id_to_node[nid] = node
        it = Gtk.TreeIter()
        it.stamp = self._stamp
        it.user_data = nid
        return it

    def get_user_data(self, it):
        if it is None or it.user_data is None:
            return None
        return self._id_to_node.get(it.user_data)

    #================================
    # master nodes and root nodes

    def set_master_node(self, node):
        self._master_node = node

    def get_master_node(self):
        return self._master_node

    def set_nested(self, nested):
        """Sets the 'nested mode' of the treemodel"""
        self._nested = nested
        self.set_root_nodes(self._roots)

    def get_nested(self):
        """Returns True if treemodel is in 'nested mode'
        'nested mode' means rows can have children.
        """
        return self._nested

    def clear(self):
        """Clear all rows from model"""
        for i in range(len(self._roots)-1, -1, -1):
            self.row_deleted(Gtk.TreePath((i,)))

        self._roots = []
        self._root_set = {}
        self._id_to_node.clear()
        self._node_to_id.clear()

    def set_root_nodes(self, roots=[]):
        """Set the root nodes of the model"""
        # clear the model
        self.clear()

        for node in roots:
            self.append(node)

        # we must have a notebook, so that we can react to NoteBook changes
        if len(roots) > 0:
            assert self._notebook is not None

    def get_root_nodes(self):
        """Returns the root nodes of the treemodel"""
        return self._roots

    def append(self, node):
        """Appends a node at the root level of the treemodel"""
        index = len(self._roots)
        self._root_set[node] = index
        self._roots.append(node)
        rowref = self.create_tree_iter(node)
        treepath = Gtk.TreePath((index,))
        self.row_inserted(treepath, rowref)
        self.row_has_child_toggled(treepath, rowref)
        self.row_has_child_toggled(treepath, rowref)

    #==============================
    # notebook callbacks

    def _on_node_changed(self, actions):
        """Callback for when a node changes"""

        # notify listeners that changes in the model will start to occur
        nodes = [a[1] for a in actions if a[0] == "changed" or
                 a[0] == "changed-recurse"]
        self.emit("node-changed-start", nodes)

        for action in actions:
            act = action[0]

            if (act == "changed" or act == "changed-recurse" or
                    act == "added"):
                node = action[1]
            else:
                node = None

            if node and node == self._master_node:
                # reset roots
                self.set_root_nodes(self._master_node.get_children())

            elif act == "changed-recurse":
                try:
                    path = self.on_get_path(node)
                except Exception:
                    continue  # node is not part of model, ignore it
                rowref = self.create_tree_iter(node)
                # TODO: is it ok to create rowref before row_deleted?

                treepath = Gtk.TreePath(path)
                self.row_deleted(treepath)
                self.row_inserted(treepath, rowref)
                self.row_has_child_toggled(treepath, rowref)

            elif act == "added":
                try:
                    path = self.on_get_path(node)
                except Exception:
                    continue  # node is not part of model, ignore it
                rowref = self.create_tree_iter(node)

                treepath = Gtk.TreePath(path)
                self.row_inserted(treepath, rowref)
                parent = node.get_parent()
                if len(parent.get_children()) == 1:
                    rowref2 = self.create_tree_iter(parent)
                    self.row_has_child_toggled(
                        Gtk.TreePath(path[:-1]), rowref2)
                self.row_has_child_toggled(treepath, rowref)

            elif act == "removed":
                parent = action[1]
                index = action[2]

                try:
                    parent_path = self.on_get_path(parent)
                except Exception:
                    continue  # node is not part of model, ignore it
                path = parent_path + (index,)

                self.row_deleted(Gtk.TreePath(path))
                rowref = self.create_tree_iter(parent)
                if len(parent.get_children()) == 0:
                    self.row_has_child_toggled(
                        Gtk.TreePath(parent_path), rowref)

        # notify listeners that changes in the model have ended
        self.emit("node-changed-end", nodes)

    #=====================================
    # Gtk.TreeModel virtual method implementation

    def do_get_flags(self):
        """Returns the flags of this treemodel"""
        return Gtk.TreeModelFlags.ITERS_PERSIST

    def do_get_n_columns(self):
        """Returns the number of columns in a treemodel"""
        return len(self._columns)

    def do_get_column_type(self, index):
        """Returns the type of a column in the treemodel"""
        return self._columns[index].type

    def on_get_iter(self, path):
        """Returns the node of a path tuple"""
        if len(path) == 0 or path[0] >= len(self._roots):
            return None

        node = self._roots[path[0]]

        for i in path[1:]:
            if i >= len(node.get_children()):
                return None
            node = node.get_children()[i]

        return node

    def do_get_iter(self, path):
        """Converts Gtk.TreePath into (bool, Gtk.TreeIter)"""
        indices = path.get_indices()
        node = self.on_get_iter(indices)
        if node is None:
            return (False, None)
        return (True, self.create_tree_iter(node))

    def on_get_path(self, rowref):
        """Returns the path tuple of a node"""
        if rowref is None:
            return ()

        path = []
        node = rowref
        while node not in self._root_set:
            path.append(node.get_attr("order"))
            node = node.get_parent()
            if node is None:
                raise Exception("treeiter is not part of model")
        path.append(self._root_set[node])

        return tuple(reversed(path))

    def do_get_path(self, it):
        """Returns the Gtk.TreePath of a Gtk.TreeIter"""
        rowref = self.get_user_data(it)
        if rowref is None:
            return Gtk.TreePath()
        return Gtk.TreePath(self.on_get_path(rowref))

    def do_get_value(self, it, column):
        """Returns a value from a row in the treemodel"""
        rowref = self.get_user_data(it)
        return self.get_column(column).get_value(rowref)

    def _iter_next_node(self, rowref):
        parent = rowref.get_parent()

        if parent is None or rowref in self._root_set:
            n = self._root_set[rowref]
            if n >= len(self._roots) - 1:
                return None
            else:
                return self._roots[n+1]

        children = parent.get_children()
        order = rowref.get_attr("order")
        assert 0 <= order < len(children)

        if order == len(children) - 1:
            return None
        else:
            return children[order+1]

    def do_iter_next(self, it):
        """Returns (bool, Gtk.TreeIter) for next sibling"""
        rowref = self.get_user_data(it)
        if rowref is None:
            return (False, None)
        nxt = self._iter_next_node(rowref)
        if nxt is None:
            return (False, None)
        new_it = self.create_tree_iter(nxt)
        it.stamp = new_it.stamp
        it.user_data = new_it.user_data
        return (True, it)

    def do_iter_children(self, parent):
        """Returns (bool, Gtk.TreeIter) for first child of parent"""
        rowref = self.get_user_data(parent) if parent is not None else None
        if rowref is None:
            if len(self._roots) > 0:
                return (True, self.create_tree_iter(self._roots[0]))
            else:
                return (False, None)
        elif self._nested and len(rowref.get_children()) > 0:
            return (True, self.create_tree_iter(rowref.get_children()[0]))
        else:
            return (False, None)

    def do_iter_has_child(self, it):
        """Returns True if treeiter has children"""
        rowref = self.get_user_data(it)
        if rowref is None:
            return False
        return self._nested and rowref.has_children()

    def do_iter_n_children(self, it):
        """Returns the number of children of a treeiter"""
        if it is None:
            return len(self._roots)
        if not self._nested:
            return 0
        rowref = self.get_user_data(it)
        if rowref is None:
            return 0
        return len(rowref.get_children())

    def do_iter_nth_child(self, parent, n):
        """Returns (bool, Gtk.TreeIter) for n'th child of parent"""
        rowref = self.get_user_data(parent) if parent is not None else None
        if rowref is None:
            if n < 0 or n >= len(self._roots):
                return (False, None)
            else:
                return (True, self.create_tree_iter(self._roots[n]))
        elif not self._nested:
            return (False, None)
        else:
            children = rowref.get_children()
            if n < 0 or n >= len(children):
                return (False, None)
            else:
                return (True, self.create_tree_iter(children[n]))

    def do_iter_parent(self, child):
        """Returns (bool, Gtk.TreeIter) for parent of child"""
        rowref = self.get_user_data(child)
        if rowref is None or rowref in self._root_set:
            return (False, None)
        else:
            parent = rowref.get_parent()
            if parent is None:
                return (False, None)
            return (True, self.create_tree_iter(parent))


GObject.type_register(BaseTreeModel)
GObject.signal_new("node-changed-start", BaseTreeModel,
                   GObject.SignalFlags.RUN_LAST,
                   GObject.TYPE_NONE, (object,))
GObject.signal_new("node-changed-end", BaseTreeModel,
                   GObject.SignalFlags.RUN_LAST,
                   GObject.TYPE_NONE, (object,))


class KeepNoteTreeModel (BaseTreeModel):
    """
    TreeModel that wraps a subset of a NoteBook

    The subset is defined by the self._roots list.
    """
    def __init__(self, roots=[]):
        BaseTreeModel.__init__(self, roots)

        self.fades = set()

        # add default node column
        #self.append_column(TreeModelColumn("node", object,
        #                                   get=lambda node: node))
        #self.set_node_column(self.get_column_by_name("node"))

        # TODO: move to treeviewer
        # init default columns
        #self.append_column(
        #    TreeModelColumn(
        #        "icon", gdk.Pixbuf,
        #        get=lambda node: get_node_icon(node, False,
        #                                       node in self.fades)))
        #self.append_column(
        #    TreeModelColumn(
        #        "icon_open", gdk.Pixbuf,
        #        get=lambda node: get_node_icon(node, True,
        #                                       node in self.fades)))
        #self.append_column(
        #    TreeModelColumn("title", str,
        #                    attr="title",
        #                    get=lambda node: node.get_attr("title")))
        #self.append_column(
        #    TreeModelColumn("title_sort", str,
        #                    attr="title",
        #                    get=lambda node: node.get_title().lower()))
        #self.append_column(
        #    TreeModelColumn("created_time2", str,
        #                    attr="created_time",
        #                    get=lambda node: self.get_time_text(node,
        #                                                    "created_time")))
        #self.append_column(
        #    TreeModelColumn("created_time2_sort", int,
        #                    attr="created_time",
        #                    get=lambda node: node.get_attr(
        #                        "created_time", 0)))
        #self.append_column(
        #    TreeModelColumn("modified_time", str,
        #                    attr="modified_time",
        #                    get=lambda node: self.get_time_text(node,
        #                                                 "modified_time")))
        #self.append_column(
        #    TreeModelColumn(
        #        "modified_time_sort", int,
        #        attr="modified_time",
        #        get=lambda node: node.get_attr("modified_time", 0)))
        #self.append_column(
        #    TreeModelColumn("order", int,
        #                    attr="order",
        #                    get=lambda node: node.get_attr("order")))
