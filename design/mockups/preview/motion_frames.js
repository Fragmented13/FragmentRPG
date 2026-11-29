// Plays the battle-in-motion board outside the canvas, for looking at it: runs the board's own logic at chosen
// times, fills the markup the way the canvas would, and takes pictures with a local Chrome.
//   node motion_frames.js still 0 960 5300 ...      -> frames/t_<ms>.png
//   node motion_frames.js film [fps]                -> frames/f_<n>.png for the whole loop
const fs = require('fs');
const path = require('path');
const { chromium } = require('/opt/node22/lib/node_modules/playwright');

const SRC = '/home/claude/rpg-mockups/project/BattleMotion.dc.html';
const ART = 'file:///home/claude/render/out/motion/';
const OUT = '/home/claude/rpg-preview/frames/';
fs.mkdirSync(OUT, { recursive: true });

let src = fs.readFileSync(SRC, 'utf8');
const blobs = fs.existsSync('/home/claude/rpg-mockups/assets/blobs.json') ? JSON.parse(fs.readFileSync('/home/claude/rpg-mockups/assets/blobs.json', 'utf8')) : {};
const LOCAL = { STAGE: ART + 'stage.jpg', LIT: ART + 'stage_lit.jpg', WAVE: ART + 'wave_sheet.png', ATLAS: 'file:///home/claude/rpg-mockups/assets/atlas.png' };
for (const k of Object.keys(LOCAL)) {
  src = src.split('@@' + k + '@@').join(LOCAL[k]);
  if (blobs[k]) src = src.split(blobs[k]).join(LOCAL[k]);
}
const xdc = src.slice(src.indexOf('<x-dc>') + 6, src.indexOf('</x-dc>'));
const helmet = xdc.slice(xdc.indexOf('<helmet>') + 8, xdc.indexOf('</helmet>'));
const markup = xdc.slice(xdc.indexOf('</helmet>') + 9);
const code = src.slice(src.indexOf('data-dc-script'));
const js = code.slice(code.indexOf('>') + 1, code.indexOf('</script>'));
const font = [400, 500, 700].map((w) => "@font-face{font-family:'Rubik';font-weight:" + w + ";src:url('file:///home/claude/rpg-preview/node_modules/@fontsource/rubik/files/rubik-latin-" + w + "-normal.woff2') format('woff2')}").join('');
const head = helmet.replace(/<link[^>]*fonts.googleapis[^>]*>/, '<style>' + font + '</style>');

class DCLogic { constructor() { this.props = {}; this.state = {}; } setState(s) { Object.assign(this.state, s); } }
const Component = new Function('DCLogic', 'performance', 'requestAnimationFrame', 'cancelAnimationFrame', js + '\nreturn Component;')(DCLogic, { now: () => 0 }, () => 0, () => 0);

function get(p, scope) {
  p = p.trim();
  if (p === 'true') return true;
  if (p === 'false') return false;
  let cur = scope;
  for (const part of p.split('.')) {
    if (cur && typeof cur === 'object' && part in cur) cur = cur[part];
    else throw new Error('no value for {{' + p + '}}');
  }
  return cur;
}
function holes(text, scope) {
  return text.replace(/\{\{([^}]+)\}\}/g, (m, p) => { const v = get(p, scope); return typeof v === 'function' ? '' : String(v); });
}
function expand(text, scope) {
  // the innermost-first order: a loop's body may hold an sc-if, never another loop
  text = text.replace(/<sc-for list="\{\{([^}]+)\}\}" as="(\w+)"[^>]*>([\s\S]*?)<\/sc-for>/g, (m, list, as, body) => {
    return get(list, scope).map((it) => expand(body, Object.assign({}, scope, { [as]: it }))).join('');
  });
  text = text.replace(/<sc-if value="\{\{([^}]+)\}\}"[^>]*>([\s\S]*?)<\/sc-if>/g, (m, c, body) => (get(c, scope) ? expand(body, scope) : ''));
  return holes(text.replace(/\son[A-Z]\w*="\{\{[^}]+\}\}"/g, ''), scope);
}
function frame(ms) {
  const c = new Component();
  c.clock = ms;
  c.playing = true;
  const vals = c.renderVals();
  const html = expand(markup, vals);
  const left = html.match(/\{\{[^}]*\}\}|<sc-/);
  if (left) throw new Error('unfilled: ' + left[0]);
  return html;
}

(async () => {
  const mode = process.argv[2] || 'still';
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-gpu', '--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 828 } });
  const shell = OUT + 'shell.html';
  fs.writeFileSync(shell, '<!doctype html><html><head><meta charset="utf-8">' + head + '</head><body><div id="root">' + frame(0) + '</div></body></html>');
  await page.goto('file://' + shell);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(400);
  const shot = async (ms, name, clip) => {
    await page.evaluate((h) => { document.getElementById('root').innerHTML = h; }, frame(ms));
    await page.screenshot({ path: OUT + name, clip: clip || { x: 0, y: 0, width: 1280, height: 828 } });
  };
  if (mode === 'still') {
    for (const a of process.argv.slice(3)) await shot(Number(a), 't_' + String(a).padStart(4, '0') + '.png');
  } else {
    const fps = Number(process.argv[3] || 20);
    const stageOnly = process.argv[4] === 'stage';
    const n = Math.round(9600 * fps / 1000);
    for (let i = 0; i < n; i++) await shot(i * 1000 / fps, 'f_' + String(i).padStart(4, '0') + '.png', stageOnly ? { x: 0, y: 0, width: 1280, height: 720 } : null);
    console.log(n, 'frames');
  }
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
