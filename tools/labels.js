// Draws the wrap-around labels used as textures: node tools/labels.js  (needs Playwright + Chrome)
const { chromium } = require('playwright');
const path = require('path');
const LABELS = [
  ['serum', 1500, 1000, '#fbf3e9', '#14233f', '#e8704f', 'glow serum', 'niacinamide + sea kelp', '30 ml · 1.0 fl oz', 0.72],
  ['mist', 1150, 1200, '#f4faf8', '#14233f', '#2f8f86', 'sea mist', 'mineral water + aloe', '120 ml · 4.0 fl oz', 0.7],
  ['cream', 2400, 500, '#14233f', '#fbf3e9', '#f6b7a3', 'night cream', 'squalane + kelp', '50 ml · 1.7 fl oz', 1],
];
const html = ([, w, h, bg, ink, accent, name, line, size, fit]) => `
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=Instrument+Sans:wght@400;600&display=swap" rel="stylesheet">
<body style="margin:0;width:${w}px;height:${h}px;background:${bg};color:${ink};font-family:'Instrument Sans';display:flex;align-items:center;justify-content:center;text-align:center;overflow:hidden">
<div style="transform:scale(${fit})">
  <div style="font:800 ${h > 600 ? 170 : 132}px/1 Syne;letter-spacing:-4px">marea</div>
  <svg width="${h > 600 ? 300 : 230}" height="34" viewBox="0 0 300 34" style="margin:${h > 600 ? 30 : 8}px 0"><path d="M4 20c36-20 72 20 108 0s72-20 108 0 46 10 76-2" fill="none" stroke="${accent}" stroke-width="9" stroke-linecap="round"/></svg>
  <div style="font:700 ${h > 600 ? 78 : 62}px/1.1 Syne">${name}</div>
  <div style="font-size:${h > 600 ? 40 : 34}px;margin-top:${h > 600 ? 26 : 10}px">${line}</div>
  <div style="font-size:${h > 600 ? 34 : 28}px;margin-top:${h > 600 ? 70 : 10}px;opacity:.65;letter-spacing:3px">${size}</div>
</div></body>`;
(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  const page = await browser.newPage();
  for (const label of LABELS) {
    await page.setViewportSize({ width: label[1], height: label[2] });
    await page.setContent(html(label), { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(__dirname, `label-${label[0]}.png`) });
  }
  await browser.close();
})();
