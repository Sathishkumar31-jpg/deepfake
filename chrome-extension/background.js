// background.js – TruthLens AI Service Worker

const DEFAULT_API = 'http://localhost:8000';

// ── Install ────────────────────────────────────────────────────────────────
chrome.runtime.onInstalled.addListener(() => {
  console.log('TruthLens AI extension installed');

  // Create context menu items
  chrome.contextMenus.create({
    id: 'truthlens-image',
    title: '🛡 Check this image with TruthLens AI',
    contexts: ['image'],
  });
  chrome.contextMenus.create({
    id: 'truthlens-selection',
    title: '🛡 Check selected text with TruthLens AI',
    contexts: ['selection'],
  });

  chrome.storage.local.set({
    settings: { apiUrl: DEFAULT_API, autoScan: false, showOverlay: true, alertFake: true },
    history: [],
  });
});

// ── Context menu handler ───────────────────────────────────────────────────
chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  const stored = await chrome.storage.local.get('settings');
  const apiUrl = stored.settings?.apiUrl || DEFAULT_API;

  if (info.menuItemId === 'truthlens-image' && info.srcUrl) {
    await analyzeImageFromContext(info.srcUrl, apiUrl, tab);
  }

  if (info.menuItemId === 'truthlens-selection' && info.selectionText) {
    await analyzeTextFromContext(info.selectionText, apiUrl, tab);
  }
});

// ── Analyze image from right-click context ─────────────────────────────────
async function analyzeImageFromContext(imgUrl, apiUrl, tab) {
  try {
    const res  = await fetch(imgUrl);
    const blob = await res.blob();
    const fd   = new FormData();
    fd.append('file', blob, 'context_image.jpg');

    const result = await fetch(`${apiUrl}/detect/image`, { method: 'POST', body: fd });
    const data   = await result.json();

    // Save to history
    const stored = await chrome.storage.local.get('history');
    const hist   = stored.history || [];
    hist.unshift({ ...data, contentType: 'image', label: 'Right-click image', timestamp: Date.now() / 1000, pageUrl: tab?.url });
    await chrome.storage.local.set({ history: hist.slice(0, 50) });

    // Inject overlay
    if (tab?.id) {
      chrome.scripting.executeScript({
        target: { tabId: tab.id },
        func: injectContextResult,
        args: [data.result, data.confidence, data.reason, imgUrl],
      });
    }

  } catch (err) {
    console.error('Context image analysis failed:', err);
  }
}

// ── Analyze selected text ──────────────────────────────────────────────────
async function analyzeTextFromContext(text, apiUrl, tab) {
  try {
    const res    = await fetch(`${apiUrl}/detect/text`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, source: 'extension-context' }),
    });
    const data = await res.json();

    const stored = await chrome.storage.local.get('history');
    const hist   = stored.history || [];
    hist.unshift({ ...data, contentType: 'text', label: text.substring(0, 40), timestamp: Date.now() / 1000 });
    await chrome.storage.local.set({ history: hist.slice(0, 50) });

    if (tab?.id) {
      chrome.scripting.executeScript({
        target: { tabId: tab.id },
        func: injectContextResult,
        args: [data.result, data.confidence, data.reason, null],
      });
    }
  } catch (err) {
    console.error('Context text analysis failed:', err);
  }
}

// ── Injected overlay function ──────────────────────────────────────────────
function injectContextResult(result, confidence, reason, imgUrl) {
  const existing = document.getElementById('truthlens-ctx-result');
  if (existing) existing.remove();

  const isFake = result === 'Fake';
  const div = document.createElement('div');
  div.id = 'truthlens-ctx-result';
  div.style.cssText = `
    position: fixed; bottom: 30px; right: 30px; z-index: 999999;
    background: rgba(7,11,20,0.97);
    border: 1px solid ${isFake ? 'rgba(239,68,68,0.6)' : 'rgba(34,197,94,0.6)'};
    border-radius: 14px; padding: 20px 24px;
    color: #e2e8f0; font-family: system-ui, sans-serif;
    box-shadow: 0 16px 48px rgba(0,0,0,0.6);
    backdrop-filter: blur(16px);
    max-width: 340px;
    animation: tlSlide 0.35s cubic-bezier(0.34,1.56,0.64,1);
  `;
  div.innerHTML = `
    <style>
      @keyframes tlSlide { from{opacity:0;transform:translateY(20px) scale(0.95)} to{opacity:1;transform:translateY(0) scale(1)} }
    </style>
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px;">
      <span style="font-size:28px;">${isFake ? '⚠️' : '✅'}</span>
      <div>
        <div style="font-size:11px;color:#475569;font-weight:600;letter-spacing:0.08em;text-transform:uppercase;">TruthLens AI</div>
        <div style="font-size:1.1rem;font-weight:800;color:${isFake ? '#ef4444' : '#22c55e'}">${result}</div>
      </div>
      <div style="margin-left:auto;text-align:right;">
        <div style="font-size:1.4rem;font-weight:900;color:${isFake ? '#ef4444' : '#22c55e'}">${Math.round(confidence)}%</div>
        <div style="font-size:10px;color:#475569;">confidence</div>
      </div>
      <button onclick="document.getElementById('truthlens-ctx-result').remove()" style="background:none;border:none;color:#475569;cursor:pointer;font-size:18px;align-self:flex-start;">✕</button>
    </div>
    <div style="font-size:12px;color:#94a3b8;line-height:1.6;padding:10px;background:rgba(255,255,255,0.03);border-radius:8px;border-left:3px solid ${isFake ? '#ef4444' : '#22c55e'}">
      ${reason.substring(0, 150)}
    </div>
  `;
  document.body.appendChild(div);
  setTimeout(() => div?.remove(), 10000);
}

// ── Message listener (from content.js) ────────────────────────────────────
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type === 'SCAN_COMPLETE') {
    console.log('Scan complete from tab:', sender.tab?.url, msg.results);
  }
  sendResponse({ ok: true });
});
