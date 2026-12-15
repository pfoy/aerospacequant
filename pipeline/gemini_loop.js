// AerospaceQuant Gemini cover loop (paste into a gemini.google.com tab with the javascript tool; see AUTORUN step 6).
// Set prompts with:  Object.assign(window.__nP, {"<key>": "<imagePrompt without the 'no text' tail>"})
// Run with:          window.__nRun(["<key>", ...])        -> poll window.__nLog / window.__nT (click times, ms)
// Redo one download: await window.__dlLast("<key>", <index of the image's More options button>)
// Gemini UI 2026-12-15: download is in the image's "More options" menu; menu items are position:fixed, so visibility
// is tested with getClientRects(), not offsetParent.
window.__nP = window.__nP || {}; window.__nT = window.__nT || {}; window.__nLog = window.__nLog || [];
const __vis = b => b.getClientRects().length > 0;
window.__dlLast = async (k, idx) => {
  const S = ms => new Promise(r => setTimeout(r, ms));
  const mo = [...document.querySelectorAll('button[aria-label="More options"]')].filter(__vis);
  if (!mo.length) return 'nomenu';
  mo[idx === undefined ? mo.length - 1 : idx].click(); await S(1200);
  const d = [...document.querySelectorAll('button,[role="menuitem"]')].filter(b => __vis(b) && b.textContent.trim().endsWith('Download'));
  if (!d.length) { document.body.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true})); return 'nodl'; }
  window.__nT[k] = Date.now(); d[d.length - 1].click();
  return 'ok';
};
window.__nOne = async (k) => {
  const S = ms => new Promise(r => setTimeout(r, ms));
  const before = new Set([...document.querySelectorAll('img')].map(x => x.src));
  const e = document.querySelector('[contenteditable="true"]'); e.focus();
  document.execCommand('insertText', false, 'Generate an image (landscape 16:9): ' + window.__nP[k] + '. No text, no letters, no logos, no people as the focus. Photorealistic.');
  await S(700);
  document.querySelector('button[aria-label="Send message"]').click();
  const t0 = Date.now();
  while (Date.now() - t0 < 400000) {
    await S(3000);
    const imgs = [...document.querySelectorAll('img')].filter(x => !before.has(x.src) && x.naturalWidth > 500 && x.complete);
    if (imgs.length) { await S(2500); const r = await window.__dlLast(k); await S(9000); return r; }
  }
  return 'timeout';
};
window.__nRun = (keys) => { (async () => { for (const k of keys) { let r; try { r = await window.__nOne(k); } catch (err) { r = 'error ' + err.message; } window.__nLog.push(k + ' ' + r); } window.__nLog.push('done'); })(); return 'started ' + keys.length; };
'loop ready';
