const express = require('express');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const app = express();
const PORT = parseInt(process.env.PORT, 10) || 3000;
const HOST = '0.0.0.0';

const DEMO_NOTEBOOK_DIR = path.join(__dirname, 'test', 'data', 'demo');
const STATIC_DIR = path.join(__dirname, 'keepnote', 'server', 'static');
const TEMPLATES_DIR = path.join(__dirname, 'keepnote', 'server', 'templates');
const IMAGES_DIR = path.join(__dirname, 'keepnote', 'images');

app.use(express.json({ limit: '10mb' }));
app.use(express.text({ type: ['text/*', 'application/xhtml+xml'], limit: '10mb' }));
app.use(express.raw({ type: 'application/octet-stream', limit: '25mb' }));

function decodeXmlEntities(str) {
  return str
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&apos;/g, "'")
    .replace(/&amp;/g, '&');
}

function parseNodeXml(xmlText) {
  const attrs = {};
  const attrRegex = /<attr\s+key="([^"]+)">([\s\S]*?)<\/attr>/g;
  let match;
  while ((match = attrRegex.exec(xmlText)) !== null) {
    const key = match[1];
    const rawVal = decodeXmlEntities(match[2]);
    if (key === 'order' || key === 'created_time' || key === 'modified_time' ||
        key === 'expanded' || key === 'expanded2' || key === 'info_sort_dir') {
      const num = Number(rawVal);
      attrs[key] = Number.isNaN(num) ? rawVal : num;
    } else {
      attrs[key] = rawVal;
    }
  }
  return attrs;
}

class NotebookStore {
  constructor(rootDir) {
    this.rootDir = rootDir;
    this.nodes = new Map();
    this.files = new Map();
    this.rootId = null;
    this.trashId = null;
    this.loadFromDisk();
  }

  loadFromDisk() {
    this.nodes.clear();
    this.files.clear();
    this.rootId = null;
    this.trashId = null;

    if (!fs.existsSync(this.rootDir)) {
      const rootId = crypto.randomUUID();
      const now = Math.floor(Date.now() / 1000);
      this.rootId = rootId;
      this.nodes.set(rootId, {
        nodeid: rootId,
        title: 'My Notes',
        content_type: 'application/x-notebook-dir',
        created_time: now,
        modified_time: now,
        order: 0,
        expanded: 1,
        parentids: [],
        childrenids: [],
        dirPath: null,
      });
      return;
    }

    const walk = (dirPath, parentId) => {
      const nodeXmlPath = path.join(dirPath, 'node.xml');
      if (!fs.existsSync(nodeXmlPath)) return null;

      const xmlText = fs.readFileSync(nodeXmlPath, 'utf8');
      const attrs = parseNodeXml(xmlText);
      const nodeid = attrs.nodeid || crypto.randomUUID();
      attrs.nodeid = nodeid;
      attrs.parentids = parentId ? [parentId] : [];
      attrs.childrenids = [];
      attrs.dirPath = dirPath;

      if (!parentId) {
        this.rootId = nodeid;
      }
      if (attrs.content_type === 'application/x-notebook-trash') {
        this.trashId = nodeid;
      }

      const nodeFiles = new Map();
      const entries = fs.readdirSync(dirPath, { withFileTypes: true });
      const childDirs = [];

      for (const entry of entries) {
        if (entry.name === '__NOTEBOOK__' || entry.name === 'node.xml') continue;
        const fullPath = path.join(dirPath, entry.name);
        if (entry.isDirectory()) {
          if (fs.existsSync(path.join(fullPath, 'node.xml'))) {
            childDirs.push(fullPath);
          }
        } else if (entry.isFile()) {
          if (entry.name === 'page.html') {
            nodeFiles.set('page.html', fs.readFileSync(fullPath, 'utf8'));
          } else {
            nodeFiles.set(entry.name, fullPath);
          }
        }
      }

      this.nodes.set(nodeid, attrs);
      this.files.set(nodeid, nodeFiles);

      const children = [];
      for (const childDir of childDirs) {
        const childId = walk(childDir, nodeid);
        if (childId) children.push(childId);
      }

      children.sort((a, b) => {
        const na = this.nodes.get(a);
        const nb = this.nodes.get(b);
        return (na.order ?? 0) - (nb.order ?? 0);
      });
      attrs.childrenids = children;

      return nodeid;
    };

    walk(this.rootDir, null);
  }

  getNodeJson(nodeid) {
    const node = this.nodes.get(nodeid);
    if (!node) return null;
    const { dirPath, ...rest } = node;
    const copy = { ...rest };
    if (!copy.parentids || copy.parentids.length === 0) {
      delete copy.parentids;
    }
    return copy;
  }

  getTree() {
    const build = (nodeid) => {
      const node = this.nodes.get(nodeid);
      if (!node) return null;
      return {
        nodeid: node.nodeid,
        title: node.title || 'Untitled',
        content_type: node.content_type || 'text/xhtml+xml',
        icon: node.icon || null,
        order: node.order ?? 0,
        created_time: node.created_time || 0,
        modified_time: node.modified_time || 0,
        expanded: Boolean(node.expanded),
        parentid: (node.parentids && node.parentids[0]) || null,
        children: (node.childrenids || []).map(build).filter(Boolean),
      };
    };
    return build(this.rootId);
  }

  createNode(nodeid, attr) {
    const id = nodeid || crypto.randomUUID();
    if (this.nodes.has(id)) {
      const err = new Error('node already exists');
      err.code = 'EXISTS';
      throw err;
    }
    const now = Math.floor(Date.now() / 1000);
    const parentId = attr.parentids && attr.parentids[0] ? attr.parentids[0] : (attr.parentid || this.rootId);
    const parent = this.nodes.get(parentId);
    if (!parent) {
      const err = new Error('parent not found');
      err.code = 'NOT_FOUND';
      throw err;
    }
    const order = parent.childrenids.length;
    const node = {
      nodeid: id,
      title: attr.title || (attr.content_type === 'application/x-notebook-dir' ? 'New Folder' : 'New Page'),
      content_type: attr.content_type || 'text/xhtml+xml',
      icon: attr.icon || undefined,
      created_time: attr.created_time || now,
      modified_time: attr.modified_time || now,
      order: attr.order !== undefined ? attr.order : order,
      expanded: attr.expanded !== undefined ? attr.expanded : 1,
      parentids: [parentId],
      childrenids: [],
      dirPath: null,
    };
    this.nodes.set(id, node);
    const nodeFiles = new Map();
    if (node.content_type === 'text/xhtml+xml') {
      const html = attr.html || `<!DOCTYPE html><html><head><meta charset="utf-8" /><title>${escapeHtml(node.title)}</title></head><body></body></html>`;
      nodeFiles.set('page.html', html);
    }
    this.files.set(id, nodeFiles);
    parent.childrenids.push(id);
    return this.getNodeJson(id);
  }

  updateNode(nodeid, attr) {
    const node = this.nodes.get(nodeid);
    if (!node) {
      const err = new Error('node not found');
      err.code = 'NOT_FOUND';
      throw err;
    }
    const now = Math.floor(Date.now() / 1000);
    if (attr.title !== undefined) node.title = attr.title;
    if (attr.icon !== undefined) node.icon = attr.icon || undefined;
    if (attr.expanded !== undefined) node.expanded = attr.expanded ? 1 : 0;
    if (attr.content_type !== undefined) node.content_type = attr.content_type;
    if (attr.order !== undefined) node.order = attr.order;
    if (attr.parentid && attr.parentid !== (node.parentids && node.parentids[0])) {
      const oldParentId = node.parentids && node.parentids[0];
      const oldParent = oldParentId ? this.nodes.get(oldParentId) : null;
      const newParent = this.nodes.get(attr.parentid);
      if (newParent) {
        if (oldParent) {
          oldParent.childrenids = oldParent.childrenids.filter((id) => id !== nodeid);
        }
        newParent.childrenids.push(nodeid);
        node.parentids = [attr.parentid];
      }
    }
    node.modified_time = now;
    return this.getNodeJson(nodeid);
  }

  deleteNode(nodeid, permanent = false) {
    const node = this.nodes.get(nodeid);
    if (!node || nodeid === this.rootId || nodeid === this.trashId) {
      const err = new Error('cannot delete node');
      err.code = 'NOT_FOUND';
      throw err;
    }

    const parentId = node.parentids && node.parentids[0];
    const isInTrash = this.isDescendantOf(nodeid, this.trashId);

    if (!permanent && this.trashId && !isInTrash) {
      if (parentId && this.nodes.has(parentId)) {
        const p = this.nodes.get(parentId);
        p.childrenids = p.childrenids.filter((id) => id !== nodeid);
      }
      const trash = this.nodes.get(this.trashId);
      trash.childrenids.push(nodeid);
      node.parentids = [this.trashId];
      node.modified_time = Math.floor(Date.now() / 1000);
      return { movedToTrash: true };
    }

    if (parentId && this.nodes.has(parentId)) {
      const p = this.nodes.get(parentId);
      p.childrenids = p.childrenids.filter((id) => id !== nodeid);
    }
    const deleteRec = (id) => {
      const n = this.nodes.get(id);
      if (!n) return;
      for (const cid of [...(n.childrenids || [])]) {
        deleteRec(cid);
      }
      this.nodes.delete(id);
      this.files.delete(id);
    };
    deleteRec(nodeid);
    return { deleted: true };
  }

  isDescendantOf(nodeid, ancestorId) {
    if (!ancestorId) return false;
    let cur = this.nodes.get(nodeid);
    while (cur && cur.parentids && cur.parentids.length > 0) {
      if (cur.parentids[0] === ancestorId) return true;
      cur = this.nodes.get(cur.parentids[0]);
    }
    return false;
  }

  search(queryText) {
    const q = (queryText || '').trim().toLowerCase();
    if (!q) return [];
    const results = [];
    for (const [nodeid, node] of this.nodes.entries()) {
      if (nodeid === this.trashId || this.isDescendantOf(nodeid, this.trashId)) continue;
      const title = (node.title || '').toLowerCase();
      const filesMap = this.files.get(nodeid);
      const html = filesMap && typeof filesMap.get('page.html') === 'string' ? filesMap.get('page.html') : '';
      const plain = html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
      const titleMatch = title.includes(q);
      const bodyMatch = plain.toLowerCase().includes(q);
      if (titleMatch || bodyMatch) {
        let snippet = '';
        if (bodyMatch) {
          const idx = plain.toLowerCase().indexOf(q);
          const start = Math.max(0, idx - 40);
          const end = Math.min(plain.length, idx + q.length + 60);
          snippet = (start > 0 ? '...' : '') + plain.slice(start, end) + (end < plain.length ? '...' : '');
        }
        results.push({
          nodeid,
          title: node.title || 'Untitled',
          content_type: node.content_type,
          icon: node.icon || null,
          snippet,
        });
      }
    }
    return results;
  }
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

const store = new NotebookStore(DEMO_NOTEBOOK_DIR);

// Static assets matching KeepNote layout
app.use('/static', express.static(STATIC_DIR));
app.use('/images', express.static(IMAGES_DIR));

app.get('/', (req, res) => {
  res.sendFile(path.join(TEMPLATES_DIR, 'home.html'));
});

// Notebook tree + search convenience endpoints for the 3-pane UI
app.get('/api/tree', (req, res) => {
  res.json({
    rootid: store.rootId,
    trashid: store.trashId,
    tree: store.getTree(),
  });
});

app.get('/api/search', (req, res) => {
  res.json({ results: store.search(req.query.q || '') });
});

app.get('/api/icons', (req, res) => {
  const iconDir = path.join(IMAGES_DIR, 'node_icons');
  const icons = fs.existsSync(iconDir)
    ? fs.readdirSync(iconDir).filter((f) => f.endsWith('.png')).sort()
    : [];
  res.json({ icons });
});

// KeepNote HTTP server protocol endpoints (matching keepnote/server/__init__.py)
app.post('/notebook/', (req, res) => {
  if ('save' in req.query) {
    return res.json({ saved: true });
  }
  if ('index' in req.query) {
    const query = req.body || {};
    const q = typeof query === 'string' ? query : (query.text || query.title || '');
    return res.json(store.search(q));
  }
  res.json({ ok: true });
});

app.get('/notebook/nodes/', (req, res) => {
  res.json({ rootids: [store.rootId] });
});

app.get('/notebook/nodes/:nodeid', (req, res) => {
  const nodeid = decodeURIComponent(req.params.nodeid);
  const json = store.getNodeJson(nodeid);
  if (!json) {
    return res.status(404).json({ error: `node not found ${nodeid}` });
  }
  res.json(json);
});

app.post('/notebook/nodes/', (req, res) => {
  try {
    const created = store.createNode(null, req.body || {});
    res.json(created);
  } catch (err) {
    res.status(err.code === 'EXISTS' ? 403 : 400).json({ error: err.message });
  }
});

app.post('/notebook/nodes/:nodeid', (req, res) => {
  try {
    const nodeid = decodeURIComponent(req.params.nodeid);
    const created = store.createNode(nodeid, req.body || {});
    res.json(created);
  } catch (err) {
    res.status(err.code === 'EXISTS' ? 403 : 400).json({ error: err.message });
  }
});

app.put('/notebook/nodes/:nodeid', (req, res) => {
  try {
    const nodeid = decodeURIComponent(req.params.nodeid);
    const updated = store.updateNode(nodeid, req.body || {});
    res.json(updated);
  } catch (err) {
    res.status(404).json({ error: err.message });
  }
});

app.delete('/notebook/nodes/:nodeid', (req, res) => {
  try {
    const nodeid = decodeURIComponent(req.params.nodeid);
    const permanent = req.query.permanent === '1' || req.query.permanent === 'true';
    const result = store.deleteNode(nodeid, permanent);
    res.json(result);
  } catch (err) {
    res.status(404).json({ error: err.message });
  }
});

app.head('/notebook/nodes/:nodeid', (req, res) => {
  const nodeid = decodeURIComponent(req.params.nodeid);
  if (!store.nodes.has(nodeid)) return res.status(404).end();
  res.status(200).end();
});

app.get('/notebook/nodes/:nodeid/*', (req, res) => {
  const nodeid = decodeURIComponent(req.params.nodeid);
  const filename = decodeURIComponent(req.params[0] || '');
  if (!store.nodes.has(nodeid)) {
    return res.status(404).json({ error: `cannot find node ${nodeid}` });
  }
  const filesMap = store.files.get(nodeid);
  if (!filename || filename.endsWith('/')) {
    return res.json({ files: filesMap ? Array.from(filesMap.keys()) : [] });
  }
  if (!filesMap || !filesMap.has(filename)) {
    return res.status(404).json({ error: `file not found: ${filename}` });
  }
  const val = filesMap.get(filename);
  if (filename === 'page.html' && typeof val === 'string') {
    res.type('text/html; charset=utf-8').send(val);
  } else if (Buffer.isBuffer(val)) {
    res.type(filename).send(val);
  } else if (typeof val === 'string' && fs.existsSync(val)) {
    res.sendFile(val);
  } else {
    res.send(val);
  }
});

const handleWriteFile = (req, res) => {
  const nodeid = decodeURIComponent(req.params.nodeid);
  const filename = decodeURIComponent(req.params[0] || '');
  const node = store.nodes.get(nodeid);
  if (!node) {
    return res.status(404).json({ error: `cannot find node ${nodeid}` });
  }
  const filesMap = store.files.get(nodeid);
  if (filename === 'page.html') {
    const content = typeof req.body === 'string' ? req.body : (req.body?.html || '');
    filesMap.set('page.html', content);
  } else {
    filesMap.set(filename, req.body);
  }
  node.modified_time = Math.floor(Date.now() / 1000);
  res.json({ ok: true, modified_time: node.modified_time });
};

app.put('/notebook/nodes/:nodeid/*', handleWriteFile);
app.post('/notebook/nodes/:nodeid/*', handleWriteFile);

app.listen(PORT, HOST, () => {
  console.log(`KeepNote server listening on http://${HOST}:${PORT}`);
});
