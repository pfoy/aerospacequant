// AerospaceQuant Gemini cover loop (paste into a gemini.google.com tab with the javascript tool; see AUTORUN step 6).
// Set prompts with:  Object.assign(window.__nP, {"<key>": "<imagePrompt without the 'no text' tail>"})
// Run with:          window.__nAdd({"<key>": "<prompt>"}) (queue) or window.__nRun(["<key>", ...])        -> poll window.__nLog / window.__nT (click times, ms)
// Redo one download: await window.__dlLast("<key>", <index of the image's More options button>)
// Gemini UI 2026-12-15: download is in the image's "More options" menu; menu items are position:fixed, so visibility
// is tested with getClientRects(), not offsetParent.
window.__nP = window.__nP || {}; window.__nT = window.__nT || {}; window.__nLog = window.__nLog || [];
const __vis = b => b.getClientRects().length > 0;
window.__dlLast = async (k, idx) => {
  const S = ms => new Promise(r => setTimeout(r, ms));
  const mo = [...document.querySelectorAll('button[aria-label="More options"]')].filter(__vis);
  if (!mo.length) return 'nomenu';
  const b = mo[idx === undefined ? mo.length - 1 : idx];
  b.scrollIntoView({block: 'center'}); await S(800);  // an off-screen button's menu never opens
  b.click(); await S(1200);
  const d = [...document.querySelectorAll('button,[role="menuitem"]')].filter(b => __vis(b) && b.textContent.trim().endsWith('Download'));
  if (!d.length) { document.body.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true})); return 'nodl'; }
  window.__nT[k] = Date.now(); d[d.length - 1].click();
  return 'ok';
};
window.__nOne = async (k) => {
  // Detect the new image by a new "More options" button (img src can change on old images), clear the box first,
  // and wait for the send button (it appears only once there is text).
  const S = ms => new Promise(r => setTimeout(r, ms));
  const nMenus = () => [...document.querySelectorAll('button[aria-label="More options"]')].filter(__vis).length;
  const m0 = nMenus();
  const e = document.querySelector('[contenteditable="true"]'); e.focus();
  document.execCommand('selectAll'); document.execCommand('delete');
  document.execCommand('insertText', false, 'Generate an image (landscape 16:9): ' + window.__nP[k] + '. No text, no letters, no logos, no people as the focus. Photorealistic.');
  let send = null; for (let i = 0; i < 10 && !send; i++) { await S(500); send = document.querySelector('button[aria-label="Send message"]'); }
  if (!send) return 'nosend';
  send.click();
  const t0 = Date.now();
  while (Date.now() - t0 < 400000) {
    await S(3000);
    if (nMenus() > m0) { let r; for (let i = 0; i < 4; i++) { await S(3000); r = await window.__dlLast(k, nMenus() - 1); if (r === 'ok') break; } await S(9000); return r; }  // menu is often not ready on the first try
  }
  return 'timeout';
};
window.__nRun = (keys) => { (async () => { for (const k of keys) { let r; try { r = await window.__nOne(k); } catch (err) { r = 'error ' + err.message; } window.__nLog.push(k + ' ' + r); } window.__nLog.push('done'); })(); return 'started ' + keys.length; };
// Queue (preferred): one image at a time, add more any time: window.__nAdd({"key": "prompt", ...})
window.__nQ = window.__nQ || [];
window.__nAdd = (obj) => { Object.assign(window.__nP, obj); window.__nQ.push(...Object.keys(obj)); if (!window.__nBusy) { window.__nBusy = true; (async () => { while (window.__nQ.length) { const k = window.__nQ.shift(); let r; try { r = await window.__nOne(k); } catch (err) { r = 'error ' + err.message; } window.__nLog.push(k + ' ' + r); } window.__nBusy = false; })(); } return 'queued, q=' + window.__nQ.length; };
'loop ready';
