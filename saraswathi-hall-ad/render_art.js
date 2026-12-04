// Rasterise an SVG to a transparent PNG at a given pixel width (for print-res artwork with filters).
// usage: node render_art.js in.svg out.png widthPx
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [inp, out, wpx] = process.argv.slice(2);
  const svg = fs.readFileSync(inp, 'utf8');
  const vb = svg.match(/viewBox="([^"]+)"/)[1].split(/\s+/).map(Number);
  const w = +wpx, h = Math.round(w * vb[3] / vb[2]);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: w, height: h } });
  await p.setContent(`<html><body style="margin:0;background:transparent">${svg.replace('<svg ', `<svg width="${w}" height="${h}" `)}</body></html>`);
  await p.screenshot({ path: out, omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
  await b.close();
})();
