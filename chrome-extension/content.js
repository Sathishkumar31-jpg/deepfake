// content.js – TruthLens AI Content Script
// Injected into every page – lightweight, no heavy scanning unless triggered

(function () {
  'use strict';

  // Avoid double-injection
  if (window.__truthlensInjected) return;
  window.__truthlensInjected = true;

  const DEFAULT_API = 'http://localhost:8000';
  let apiUrl = DEFAULT_API;

  // Load API URL from storage
  chrome.storage.local.get('settings', (data) => {
    if (data.settings?.apiUrl) apiUrl = data.settings.apiUrl;
  });

  // ── Listen for messages from popup or background ─────────────────────────
  chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
    if (msg.type === 'EXTRACT_CONTENT') {
      sendResponse(extractContent());
    }
    if (msg.type === 'SHOW_OVERLAY') {
      showOverlay(msg.fakeCount, msg.totalCount);
    }
    return true;
  });

  // ── Extract content from DOM ──────────────────────────────────────────────
  function extractContent() {
    const text = document.body?.innerText?.substring(0, 5000) || '';
    const images = Array.from(document.querySelectorAll('img'))
      .map(img => img.src || img.getAttribute('data-src'))
      .filter(src => src && src.startsWith('http'))
      .slice(0, 10);
    const videos = Array.from(document.querySelectorAll('video source'))
      .map(v => v.src)
      .filter(Boolean)
      .slice(0, 3);
    return { text, images, videos, url: location.href, title: document.title };
  }

  // ── Show overlay banner ──────────────────────────────────────────────────
  function showOverlay(fakeCount, totalCount) {
    const old = document.getElementById('__truthlens_banner');
    if (old) old.remove();

    const div = document.createElement('div');
    div.id = '__truthlens_banner';
    div.innerHTML = `
      <div style="
        position:fixed;top:0;left:0;right:0;z-index:2147483647;
        background:rgba(7,11,20,0.96);
        border-bottom:2px solid #ef4444;
        padding:10px 20px;
        display:flex;align-items:center;gap:12px;
        font-family:system-ui,sans-serif;font-size:13px;color:#e2e8f0;
        backdrop-filter:blur(12px);
      ">
        <span style="font-size:18px">⚠️</span>
        <strong style="color:#ef4444">TruthLens AI Warning:</strong>
        <span>${fakeCount} of ${totalCount} analyzed items flagged as potentially <strong style="color:#ef4444">synthetic/deepfake</strong></span>
        <button onclick="document.getElementById('__truthlens_banner').remove()"
          style="margin-left:auto;background:none;border:1px solid #475569;border-radius:6px;
                 color:#94a3b8;cursor:pointer;padding:4px 10px;font-size:12px;">
          Dismiss
        </button>
      </div>
    `;
    document.body.prepend(div);
    setTimeout(() => div?.remove(), 12000);
  }

})();
