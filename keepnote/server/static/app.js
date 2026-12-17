(function () {
  const state = {
    tree: null,
    rootid: null,
    trashid: null,
    nodeMap: new Map(),
    selectedNodeId: null,
    expandedIds: new Set(),
    sortBy: 'order',
    sortDir: 1,
    searchResults: null,
    saveTimer: null,
    savedRange: null,
  };

  const els = {
    treeContainer: document.getElementById('tree-container'),
    listTbody: document.getElementById('list-tbody'),
    editorTitle: document.getElementById('editor-title'),
    editorContent: document.getElementById('editor-content'),
    editorNodeIcon: document.getElementById('editor-node-icon'),
    saveIndicator: document.getElementById('save-indicator'),
    statusPath: document.getElementById('status-path'),
    statusCount: document.getElementById('status-count'),
    searchInput: document.getElementById('search-input'),
    searchClear: document.getElementById('search-clear'),
    treePane: document.getElementById('tree-pane'),
    listPane: document.getElementById('list-pane'),
    rightArea: document.getElementById('right-area'),
    iconModal: document.getElementById('icon-modal'),
    iconGrid: document.getElementById('icon-grid'),
    linkModal: document.getElementById('link-modal'),
    linkUrlInput: document.getElementById('link-url-input'),
  };

  function getIconUrl(node, isExpanded) {
    if (node.icon) {
      return '/images/node_icons/' + encodeURIComponent(node.icon);
    }
    if (node.content_type === 'application/x-notebook-trash') {
      return '/images/node_icons/trash.png';
    }
    if (node.content_type === 'application/x-notebook-dir' || (node.children && node.children.length > 0)) {
      return isExpanded ? '/images/node_icons/folder-open.png' : '/images/node_icons/folder.png';
    }
    return '/images/node_icons/note.png';
  }

  function formatTimestamp(ts) {
    if (!ts) return '';
    const d = new Date(ts * 1000);
    return d.toLocaleString(undefined, {
      year: 'numeric',
      month: 'short',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    });
  }

  function indexTree(node, parent) {
    node._parent = parent;
    state.nodeMap.set(node.nodeid, node);
    if (node.expanded) {
      state.expandedIds.add(node.nodeid);
    }
    for (const child of node.children || []) {
      indexTree(child, node);
    }
  }

  async function loadTree(selectId) {
    const res = await fetch('/api/tree');
    const data = await res.json();
    state.tree = data.tree;
    state.rootid = data.rootid;
    state.trashid = data.trashid;
    state.nodeMap.clear();
    if (state.tree) {
      indexTree(state.tree, null);
    }

    let targetId = selectId || state.selectedNodeId;
    if (!targetId || !state.nodeMap.has(targetId)) {
      const firstChild = state.tree?.children?.find((c) => c.nodeid !== state.trashid);
      targetId = firstChild ? firstChild.nodeid : state.rootid;
    }

    renderTree();
    await selectNode(targetId);
  }

  function renderTree() {
    els.treeContainer.innerHTML = '';
    if (!state.tree) return;

    const renderNode = (node, depth) => {
      const hasChildren = (node.children || []).length > 0;
      const isExpanded = state.expandedIds.has(node.nodeid);

      const row = document.createElement('div');
      row.className = 'tree-node-row' + (node.nodeid === state.selectedNodeId ? ' selected' : '');
      row.style.paddingLeft = (6 + depth * 16) + 'px';
      row.dataset.nodeid = node.nodeid;

      const toggle = document.createElement('span');
      toggle.className = 'tree-toggle';
      toggle.textContent = hasChildren ? (isExpanded ? '▾' : '▸') : '';
      toggle.addEventListener('click', (e) => {
        e.stopPropagation();
        if (!hasChildren) return;
        if (isExpanded) state.expandedIds.delete(node.nodeid);
        else state.expandedIds.add(node.nodeid);
        renderTree();
      });

      const img = document.createElement('img');
      img.className = 'tree-icon';
      img.src = getIconUrl(node, isExpanded);
      img.alt = '';

      const label = document.createElement('span');
      label.className = 'tree-label';
      label.textContent = node.title;

      row.appendChild(toggle);
      row.appendChild(img);
      row.appendChild(label);

      row.addEventListener('click', () => {
        state.searchResults = null;
        els.searchInput.value = '';
        els.searchClear.style.display = 'none';
        selectNode(node.nodeid);
      });

      els.treeContainer.appendChild(row);

      if (hasChildren && isExpanded) {
        for (const child of node.children) {
          renderNode(child, depth + 1);
        }
      }
    };

    renderNode(state.tree, 0);
  }

  function renderListView() {
    els.listTbody.innerHTML = '';
    let items = [];

    if (state.searchResults !== null) {
      items = state.searchResults.map((r) => state.nodeMap.get(r.nodeid) || r);
    } else {
      const node = state.nodeMap.get(state.selectedNodeId);
      if (node) {
        const listParent = (node.children && node.children.length > 0) || node.content_type === 'application/x-notebook-dir' || node.content_type === 'application/x-notebook-trash'
          ? node
          : (node._parent || node);
        items = [...(listParent.children || [])];
      }
    }

    items.sort((a, b) => {
      const va = a[state.sortBy] ?? '';
      const vb = b[state.sortBy] ?? '';
      if (typeof va === 'number' && typeof vb === 'number') {
        return (va - vb) * state.sortDir;
      }
      return String(va).localeCompare(String(vb)) * state.sortDir;
    });

    for (const item of items) {
      const tr = document.createElement('tr');
      if (item.nodeid === state.selectedNodeId) {
        tr.className = 'selected';
      }
      const tdTitle = document.createElement('td');
      const wrap = document.createElement('div');
      wrap.className = 'list-title-cell';
      const icon = document.createElement('img');
      icon.src = getIconUrl(item, false);
      icon.alt = '';
      const span = document.createElement('span');
      span.textContent = item.title || 'Untitled';
      wrap.appendChild(icon);
      wrap.appendChild(span);
      tdTitle.appendChild(wrap);

      const tdCreated = document.createElement('td');
      tdCreated.textContent = formatTimestamp(item.created_time);

      const tdMod = document.createElement('td');
      tdMod.textContent = formatTimestamp(item.modified_time);

      tr.appendChild(tdTitle);
      tr.appendChild(tdCreated);
      tr.appendChild(tdMod);

      tr.addEventListener('click', () => selectNode(item.nodeid));
      tr.addEventListener('dblclick', () => {
        if ((item.children || []).length > 0) {
          state.expandedIds.add(item.nodeid);
          renderTree();
        }
      });
      els.listTbody.appendChild(tr);
    }

    els.statusCount.textContent = `${items.length} item${items.length === 1 ? '' : 's'}`;
  }

  function rewriteHtmlForEditor(html, nodeid) {
    const parser = new DOMParser();
    const doc = parser.parseFromString(html || '<body></body>', 'text/html');
    const body = doc.body || doc.documentElement;
    if (!body) return '';

    const imgs = body.querySelectorAll('img');
    for (const img of imgs) {
      const src = img.getAttribute('src');
      if (src && !src.startsWith('http://') && !src.startsWith('https://') && !src.startsWith('/') && !src.startsWith('data:')) {
        img.dataset.origSrc = src;
        img.setAttribute('src', `/notebook/nodes/${encodeURIComponent(nodeid)}/${encodeURIComponent(src)}`);
      }
    }
    return body.innerHTML;
  }

  function serializeEditorHtml(title) {
    const clone = els.editorContent.cloneNode(true);
    const imgs = clone.querySelectorAll('img');
    for (const img of imgs) {
      if (img.dataset.origSrc) {
        img.setAttribute('src', img.dataset.origSrc);
        img.removeAttribute('data-orig-src');
      }
    }
    return `<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">\n<html xmlns="http://www.w3.org/1999/xhtml">\n<head>\n<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />\n<title>${title.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</title>\n</head><body>${clone.innerHTML}</body></html>`;
  }

  function getBreadcrumb(node) {
    const parts = [];
    let cur = node;
    while (cur) {
      parts.unshift(cur.title);
      cur = cur._parent;
    }
    return parts.join(' / ');
  }

  async function selectNode(nodeid) {
    if (state.saveTimer) {
      clearTimeout(state.saveTimer);
      state.saveTimer = null;
      await saveCurrentNote();
    }

    state.selectedNodeId = nodeid;
    const node = state.nodeMap.get(nodeid);
    if (!node) return;

    // Expand ancestors so selected node is visible in tree
    let p = node._parent;
    while (p) {
      state.expandedIds.add(p.nodeid);
      p = p._parent;
    }

    renderTree();
    renderListView();

    els.editorTitle.value = node.title || '';
    els.editorNodeIcon.src = getIconUrl(node, false);
    els.statusPath.textContent = getBreadcrumb(node);
    els.saveIndicator.textContent = 'Saved';

    if (node.content_type === 'text/xhtml+xml') {
      els.editorContent.contentEditable = 'true';
      const res = await fetch(`/notebook/nodes/${encodeURIComponent(nodeid)}/page.html`);
      if (res.ok) {
        const html = await res.text();
        els.editorContent.innerHTML = rewriteHtmlForEditor(html, nodeid);
      } else {
        els.editorContent.innerHTML = '';
      }
    } else {
      els.editorContent.contentEditable = 'false';
      const childCount = (node.children || []).length;
      els.editorContent.innerHTML = `<p style="color:#666;">Folder: <strong>${node.title}</strong> (${childCount} child item${childCount === 1 ? '' : 's'})</p>`;
    }
  }

  async function saveCurrentNote() {
    const nodeid = state.selectedNodeId;
    const node = state.nodeMap.get(nodeid);
    if (!node) return;

    els.saveIndicator.textContent = 'Saving...';
    const newTitle = els.editorTitle.value.trim() || 'Untitled';
    if (newTitle !== node.title) {
      node.title = newTitle;
      await fetch(`/notebook/nodes/${encodeURIComponent(nodeid)}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: newTitle }),
      });
      renderTree();
      renderListView();
      els.statusPath.textContent = getBreadcrumb(node);
    }

    if (node.content_type === 'text/xhtml+xml') {
      const html = serializeEditorHtml(newTitle);
      const res = await fetch(`/notebook/nodes/${encodeURIComponent(nodeid)}/page.html`, {
        method: 'PUT',
        headers: { 'Content-Type': 'text/html' },
        body: html,
      });
      if (res.ok) {
        const data = await res.json();
        node.modified_time = data.modified_time;
      }
    }

    els.saveIndicator.textContent = 'Saved';
  }

  function scheduleSave() {
    els.saveIndicator.textContent = 'Unsaved';
    if (state.saveTimer) clearTimeout(state.saveTimer);
    state.saveTimer = setTimeout(() => {
      state.saveTimer = null;
      saveCurrentNote();
    }, 600);
  }

  async function createNode(contentType) {
    const current = state.nodeMap.get(state.selectedNodeId) || state.tree;
    const parentId = (current.content_type === 'application/x-notebook-dir' || (current.children && current.children.length > 0))
      ? current.nodeid
      : (current._parent ? current._parent.nodeid : state.rootid);

    const title = contentType === 'application/x-notebook-dir' ? 'New Folder' : 'New Page';
    const res = await fetch('/notebook/nodes/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title,
        content_type: contentType,
        parentid: parentId,
      }),
    });
    if (res.ok) {
      const created = await res.json();
      state.expandedIds.add(parentId);
      await loadTree(created.nodeid);
      els.editorTitle.focus();
      els.editorTitle.select();
    }
  }

  async function deleteSelectedNode() {
    const nodeid = state.selectedNodeId;
    if (!nodeid || nodeid === state.rootid || nodeid === state.trashid) return;
    const node = state.nodeMap.get(nodeid);
    const parentId = node?._parent?.nodeid || state.rootid;
    const res = await fetch(`/notebook/nodes/${encodeURIComponent(nodeid)}`, { method: 'DELETE' });
    if (res.ok) {
      await loadTree(parentId);
    }
  }

  // Handle internal nbk:/// links and external links in editor
  els.editorContent.addEventListener('click', (e) => {
    const anchor = e.target.closest('a');
    if (!anchor) return;
    const href = anchor.getAttribute('href') || '';
    if (href.startsWith('nbk:///')) {
      e.preventDefault();
      const targetId = href.slice('nbk:///'.length);
      if (state.nodeMap.has(targetId)) {
        selectNode(targetId);
      }
    } else if (href && (e.ctrlKey || e.metaKey || !els.editorContent.isContentEditable)) {
      e.preventDefault();
      window.open(href, '_blank', 'noopener');
    }
  });

  els.editorContent.addEventListener('input', scheduleSave);
  els.editorTitle.addEventListener('input', scheduleSave);

  // Toolbar commands
  document.querySelectorAll('[data-cmd]').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.execCommand(btn.dataset.cmd, false, null);
      els.editorContent.focus();
      scheduleSave();
      closeMenus();
    });
  });

  document.getElementById('btn-color-picker').addEventListener('input', (e) => {
    document.execCommand('foreColor', false, e.target.value);
    els.editorContent.focus();
    scheduleSave();
  });

  document.getElementById('btn-new-folder').addEventListener('click', () => createNode('application/x-notebook-dir'));
  document.getElementById('menu-new-folder').addEventListener('click', () => { closeMenus(); createNode('application/x-notebook-dir'); });
  document.getElementById('btn-new-page').addEventListener('click', () => createNode('text/xhtml+xml'));
  document.getElementById('menu-new-page').addEventListener('click', () => { closeMenus(); createNode('text/xhtml+xml'); });
  document.getElementById('btn-save').addEventListener('click', saveCurrentNote);
  document.getElementById('menu-save').addEventListener('click', () => { closeMenus(); saveCurrentNote(); });
  document.getElementById('btn-delete').addEventListener('click', deleteSelectedNode);
  document.getElementById('menu-delete').addEventListener('click', () => { closeMenus(); deleteSelectedNode(); });
  document.getElementById('menu-rename').addEventListener('click', () => {
    closeMenus();
    els.editorTitle.focus();
    els.editorTitle.select();
  });

  document.getElementById('menu-export-html').addEventListener('click', () => {
    closeMenus();
    const title = els.editorTitle.value.trim() || 'note';
    const html = serializeEditorHtml(title);
    const blob = new Blob([html], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = title.replace(/[^a-z0-9_-]+/gi, '_') + '.html';
    a.click();
    URL.revokeObjectURL(url);
  });

  document.getElementById('menu-layout-vertical').addEventListener('click', () => {
    closeMenus();
    els.rightArea.classList.remove('horizontal');
  });
  document.getElementById('menu-layout-horizontal').addEventListener('click', () => {
    closeMenus();
    els.rightArea.classList.add('horizontal');
  });

  // Search
  let searchTimer = null;
  els.searchInput.addEventListener('input', () => {
    const q = els.searchInput.value.trim();
    els.searchClear.style.display = q ? 'inline-block' : 'none';
    if (searchTimer) clearTimeout(searchTimer);
    searchTimer = setTimeout(async () => {
      if (!q) {
        state.searchResults = null;
        renderListView();
        return;
      }
      const res = await fetch('/api/search?q=' + encodeURIComponent(q));
      const data = await res.json();
      state.searchResults = data.results || [];
      renderListView();
    }, 200);
  });

  els.searchClear.addEventListener('click', () => {
    els.searchInput.value = '';
    els.searchClear.style.display = 'none';
    state.searchResults = null;
    renderListView();
  });

  // ListView sorting
  document.querySelectorAll('#list-table thead th').forEach((th) => {
    th.addEventListener('click', () => {
      const col = th.dataset.sort;
      if (state.sortBy === col) state.sortDir *= -1;
      else {
        state.sortBy = col;
        state.sortDir = 1;
      }
      renderListView();
    });
  });

  // Menubar dropdown behavior
  function closeMenus() {
    document.querySelectorAll('.menu-item.open').forEach((m) => m.classList.remove('open'));
  }

  document.querySelectorAll('.menu-trigger').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      const parent = btn.closest('.menu-item');
      const wasOpen = parent.classList.contains('open');
      closeMenus();
      if (!wasOpen) parent.classList.add('open');
    });
  });
  document.addEventListener('click', closeMenus);

  // Icon picker modal
  document.getElementById('btn-change-icon').addEventListener('click', async () => {
    const res = await fetch('/api/icons');
    const data = await res.json();
    els.iconGrid.innerHTML = '';
    for (const iconName of data.icons) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'icon-choice';
      btn.title = iconName;
      const img = document.createElement('img');
      img.src = '/images/node_icons/' + encodeURIComponent(iconName);
      btn.appendChild(img);
      btn.addEventListener('click', async () => {
        const nodeid = state.selectedNodeId;
        const node = state.nodeMap.get(nodeid);
        if (node) {
          node.icon = iconName;
          await fetch(`/notebook/nodes/${encodeURIComponent(nodeid)}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ icon: iconName }),
          });
          els.editorNodeIcon.src = getIconUrl(node, false);
          renderTree();
          renderListView();
        }
        els.iconModal.style.display = 'none';
      });
      els.iconGrid.appendChild(btn);
    }
    els.iconModal.style.display = 'flex';
  });
  document.getElementById('icon-modal-close').addEventListener('click', () => {
    els.iconModal.style.display = 'none';
  });

  // Insert Link modal
  document.getElementById('btn-insert-link').addEventListener('click', () => {
    const sel = window.getSelection();
    if (sel.rangeCount > 0) {
      state.savedRange = sel.getRangeAt(0);
    }
    els.linkUrlInput.value = '';
    els.linkModal.style.display = 'flex';
    els.linkUrlInput.focus();
  });
  document.getElementById('link-modal-close').addEventListener('click', () => {
    els.linkModal.style.display = 'none';
  });
  document.getElementById('link-apply-btn').addEventListener('click', () => {
    const url = els.linkUrlInput.value.trim();
    els.linkModal.style.display = 'none';
    if (!url) return;
    els.editorContent.focus();
    if (state.savedRange) {
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(state.savedRange);
    }
    document.execCommand('createLink', false, url);
    scheduleSave();
  });

  // Resizable Splitters
  const splitterV = document.getElementById('splitter-v');
  splitterV.addEventListener('mousedown', (e) => {
    e.preventDefault();
    const onMove = (ev) => {
      const w = Math.max(150, Math.min(500, ev.clientX));
      els.treePane.style.width = w + 'px';
    };
    const onUp = () => {
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
    };
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
  });

  const splitterH = document.getElementById('splitter-h');
  splitterH.addEventListener('mousedown', (e) => {
    e.preventDefault();
    const rect = els.rightArea.getBoundingClientRect();
    const onMove = (ev) => {
      if (els.rightArea.classList.contains('horizontal')) {
        const w = Math.max(160, Math.min(rect.width - 200, ev.clientX - rect.left));
        els.listPane.style.width = w + 'px';
      } else {
        const h = Math.max(90, Math.min(rect.height - 150, ev.clientY - rect.top));
        els.listPane.style.height = h + 'px';
      }
    };
    const onUp = () => {
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
    };
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
  });

  loadTree();
})();
