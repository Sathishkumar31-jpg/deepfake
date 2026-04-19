// popup.js – TruthLens AI Chrome Extension Popup Logic

const DEFAULT_API = 'http://localhost:8000';
let scanResults = [];
let history = [];
let settings = { apiUrl: DEFAULT_API, autoScan: false, showOverlay: true, alertFake: true };

// ── Init ─────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
  await loadSettings();
  await loadHistory();
  updateStatus('ready', '🔵', 'Ready to scan');
});

// ── Tabs ─────────────────────────────────────────────────────────────────────
function showTab(name) {
  ['scan', 'results', 'settings'].forEach(t => {
    document.getElementById(`panel-${t}`).style.display = t === name ? 'block' : 'none';
    document.getElementById(`tab-${t}`).classList.toggle('active', t === name);
  });
  if (name === 'results') renderHistory();
}

// ── Settings ─────────────────────────────────────────────────────────────────
async function loadSettings() {
  const stored = await chrome.storage.local.get('settings');
  if (stored.settings) {
    settings = { ...settings, ...stored.settings };
  }
  document.getElementById('api-url').value     = settings.apiUrl;
  document.getElementById('auto-scan').checked  = settings.autoScan;
  document.getElementById('show-overlay').checked = settings.showOverlay;
  document.getElementById('alert-fake').checked  = settings.alertFake;
}

async function saveSettings() {
  settings.apiUrl      = document.getElementById('api-url').value.trim();
  settings.autoScan    = document.getElementById('auto-scan').checked;
  settings.showOverlay = document.getElementById('show-overlay').checked;
  settings.alertFake   = document.getElementById('alert-fake').checked;
  await chrome.storage.local.set({ settings });
  await chrome.storage.local.set({ apiUrl: settings.apiUrl });
  updateStatus('saved', '✅', 'Settings saved!');
  setTimeout(() => updateStatus('ready', '🔵', 'Ready to scan'), 2000);
}

// ── History ───────────────────────────────────────────────────────────────────
async function loadHistory() {
  const stored = await chrome.storage.local.get('history');
  history = stored.history || [];
}

async function saveHistory() {
  const trimmed = history.slice(0, 50); // keep last 50
  await chrome.storage.local.set({ history: trimmed });
}

function renderHistory() {
  const container = document.getElementById('history-container');
  if (history.length === 0) {
    container.innerHTML = `<div class="empty"><div class="empty-icon">📋</div><p>No scan history yet.</p></div>`;
    return;
  }
  container.innerHTML = history.map(item => buildResultCard(item)).join('');
}

// ── Status ────────────────────────────────────────────────────────────────────
function updateStatus(state, icon, text) {
  document.getElementById('status-icon').textContent = icon;
  document.getElementById('status-text').textContent = text;
}

// ── Main Scan ─────────────────────────────────────────────────────────────────
async function scanPage() {
  updateStatus('scanning', '🔄', 'Scanning page…');
  document.getElementById('scan-results-container').innerHTML = `
    <div class="loading"><div class="spinner"></div>Analyzing content…</div>`;

  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

    // Inject content script to extract page data
    const results = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: extractPageContent,
    });

    const pageData = results[0]?.result;
    if (!pageData) throw new Error('Could not extract page content');

    const detectionResults = [];

    // Analyze text if found
    if (pageData.text && pageData.text.length > 50) {
      try {
        const r = await callAPI('/detect/text', { text: pageData.text.substring(0, 3000), source: 'extension' }, 'json');
        detectionResults.push({ ...r, contentType: 'text', label: 'Page Text', source: tab.url });
      } catch (e) {
        console.warn('Text analysis failed:', e.message);
      }
    }

    // Analyze images (top 3)
    for (const imgUrl of pageData.images.slice(0, 3)) {
      try {
        const blob = await fetchImageAsBlob(imgUrl);
        if (!blob) continue;
        const r = await callAPI('/detect/image', { file: blob, filename: 'page_image.jpg' }, 'form');
        detectionResults.push({ ...r, contentType: 'image', label: shortenUrl(imgUrl), source: imgUrl });
      } catch (e) {
        console.warn('Image analysis failed:', e.message);
      }
    }

    scanResults = detectionResults;

    // Add to history
    detectionResults.forEach(r => {
      history.unshift({ ...r, timestamp: Date.now() / 1000, pageUrl: tab.url, pageTitle: tab.title });
    });
    await saveHistory();

    // Show overlay on page if enabled
    if (settings.showOverlay) {
      const fakeCount = detectionResults.filter(r => r.result === 'Fake').length;
      if (fakeCount > 0) {
        chrome.scripting.executeScript({
          target: { tabId: tab.id },
          func: showPageAlert,
          args: [fakeCount, detectionResults.length],
        });
      }
    }

    renderScanResults(detectionResults, tab);

    const fakeItems = detectionResults.filter(r => r.result === 'Fake');
    if (fakeItems.length > 0) {
      updateStatus('fake', '⚠️', `${fakeItems.length} fake item(s) detected!`);
    } else if (detectionResults.length === 0) {
      updateStatus('none', '⚪', 'No analyzable content found');
    } else {
      updateStatus('clean', '✅', `All ${detectionResults.length} items appear real`);
    }

  } catch (err) {
    updateStatus('error', '❌', `Error: ${err.message}`);
    document.getElementById('scan-results-container').innerHTML = `
      <div class="empty">
        <div class="empty-icon">❌</div>
        <p>${err.message}<br/><small>Is the backend running?</small></p>
      </div>`;
  }
}

// ── Scan selected text ────────────────────────────────────────────────────────
async function scanSelected() {
  updateStatus('scanning', '🔄', 'Analyzing selection…');
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const results = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => window.getSelection().toString(),
    });
    const selectedText = results[0]?.result?.trim();
    if (!selectedText || selectedText.length < 20) {
      updateStatus('error', '⚠️', 'Select more text first (min 20 chars)');
      return;
    }
    const r = await callAPI('/detect/text', { text: selectedText, source: 'extension' }, 'json');
    const result = { ...r, contentType: 'text', label: `"${selectedText.substring(0,40)}…"`, source: 'Selection' };
    scanResults = [result];
    history.unshift({ ...result, timestamp: Date.now() / 1000 });
    await saveHistory();
    renderScanResults([result], tab);
    updateStatus(r.result === 'Fake' ? 'fake' : 'clean',
      r.result === 'Fake' ? '⚠️' : '✅',
      `Selection: ${r.result} (${Math.round(r.confidence)}%)`);
  } catch (err) {
    updateStatus('error', '❌', `Failed: ${err.message}`);
  }
}

// ── Render results ────────────────────────────────────────────────────────────
function renderScanResults(results, tab) {
  const container = document.getElementById('scan-results-container');
  if (results.length === 0) {
    container.innerHTML = `<div class="empty"><div class="empty-icon">🔍</div><p>No analyzable content found on this page.</p></div>`;
    return;
  }
  const header = `<p class="results-title">Detection Results (${results.length} item${results.length !== 1 ? 's' : ''})</p>`;
  container.innerHTML = header + results.map(r => buildResultCard(r)).join('');
}

function buildResultCard(item) {
  const isFake = item.result === 'Fake';
  const conf   = Math.round(item.confidence || 0);
  const icons  = { image: '🖼', video: '🎬', audio: '🎵', text: '📝' };
  const icon   = icons[item.type || item.contentType] || '📄';
  return `
    <div class="result-item ${isFake ? 'fake-item' : 'real-item'}">
      <span class="result-icon">${icon}</span>
      <div class="result-info">
        <div class="result-name">${escapeHtml(item.label || item.type || 'Content')}</div>
        <div class="result-detail">${escapeHtml((item.reason || '').substring(0, 70))}…</div>
        <div class="conf-bar">
          <div class="conf-fill ${isFake ? 'fake' : 'real'}" style="width:${conf}%"></div>
        </div>
      </div>
      <div style="display:flex;flex-direction:column;align-items:flex-end;gap:6px;flex-shrink:0;">
        <span class="result-badge ${isFake ? 'badge-fake' : 'badge-real'}">${isFake ? '⚠ FAKE' : '✓ REAL'}</span>
        <span style="font-size:0.72rem;color:#94a3b8;font-family:monospace;">${conf}%</span>
      </div>
    </div>`;
}

// ── Clear results ─────────────────────────────────────────────────────────────
function clearResults() {
  scanResults = [];
  document.getElementById('scan-results-container').innerHTML = `
    <div class="empty"><div class="empty-icon">🛡</div><p>Results cleared.</p></div>`;
  updateStatus('ready', '🔵', 'Ready to scan');
}

// ── API calls ─────────────────────────────────────────────────────────────────
async function callAPI(endpoint, data, mode) {
  const apiUrl = settings.apiUrl || DEFAULT_API;
  let body, headers = {};

  if (mode === 'json') {
    body = JSON.stringify(data);
    headers['Content-Type'] = 'application/json';
  } else {
    const fd = new FormData();
    fd.append('file', data.file, data.filename || 'file.jpg');
    body = fd;
  }

  const res = await fetch(`${apiUrl}${endpoint}`, { method: 'POST', headers: mode === 'json' ? headers : {}, body });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

async function fetchImageAsBlob(url) {
  try {
    const res = await fetch(url, { mode: 'cors' });
    if (!res.ok) return null;
    const blob = await res.blob();
    if (!blob.type.startsWith('image/')) return null;
    if (blob.size < 5000) return null; // skip tiny icons
    return blob;
  } catch {
    return null;
  }
}

// ── Utilities ─────────────────────────────────────────────────────────────────
function shortenUrl(url) {
  try { return new URL(url).pathname.split('/').pop() || 'image.jpg'; } catch { return 'image'; }
}
function escapeHtml(str) {
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

// ── Functions injected into page ──────────────────────────────────────────────
function extractPageContent() {
  // Extract visible text
  const bodyText = document.body ? document.body.innerText : '';

  // Extract image URLs (skip data URIs, small icons)
  const imgs = Array.from(document.querySelectorAll('img'))
    .map(img => img.src)
    .filter(src => src && src.startsWith('http') && !src.includes('icon') && !src.includes('logo'));

  return { text: bodyText.substring(0, 5000), images: imgs };
}

function showPageAlert(fakeCount, total) {
  const existing = document.getElementById('truthlens-alert');
  if (existing) existing.remove();

  const div = document.createElement('div');
  div.id = 'truthlens-alert';
  div.style.cssText = `
    position: fixed; top: 80px; right: 20px; z-index: 999999;
    background: rgba(7,11,20,0.95); border: 1px solid rgba(239,68,68,0.5);
    border-radius: 12px; padding: 16px 20px; color: #e2e8f0;
    font-family: system-ui, sans-serif; font-size: 14px; max-width: 300px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5); backdrop-filter: blur(12px);
    animation: slideIn 0.3s ease;
  `;
  div.innerHTML = `
    <style>@keyframes slideIn{from{opacity:0;transform:translateX(20px)}to{opacity:1;transform:translateX(0)}}</style>
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
      <span style="font-size:20px;">⚠️</span>
      <strong style="color:#ef4444;">Fake Content Detected</strong>
      <button onclick="document.getElementById('truthlens-alert').remove()" style="margin-left:auto;background:none;border:none;color:#94a3b8;cursor:pointer;font-size:16px;">✕</button>
    </div>
    <p style="color:#94a3b8;font-size:13px;margin:0;">${fakeCount} of ${total} item(s) flagged as potentially synthetic by <strong style="color:#00d4ff;">TruthLens AI</strong></p>
  `;
  document.body.appendChild(div);
  setTimeout(() => div?.remove(), 8000);
}
