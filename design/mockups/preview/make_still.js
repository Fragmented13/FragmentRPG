// Writes the still Battle board from the motion board at one moment, so the two can never disagree:
// the same stage, formation, plates and numbers, as plain markup.   node make_still.js 3900
const fs = require('fs');
const SRC = '/home/claude/rpg-mockups/project/BattleMotion.dc.html';
const src = fs.readFileSync(SRC, 'utf8');
const xdc = src.slice(src.indexOf('<x-dc>') + 6, src.indexOf('</x-dc>'));
const helmet = xdc.slice(xdc.indexOf('<helmet>'), xdc.indexOf('</helmet>') + 9);
let markup = xdc.slice(xdc.indexOf('</helmet>') + 9);
const code = src.slice(src.indexOf('data-dc-script'));
const js = code.slice(code.indexOf('>') + 1, code.indexOf('</script>'));
class DCLogic { constructor() { this.props = {}; this.state = {}; } setState(s) { Object.assign(this.state, s); } }
const Component = new Function('DCLogic', 'performance', 'requestAnimationFrame', 'cancelAnimationFrame', js + '\nreturn Component;')(DCLogic, { now: () => 0 }, () => 0, () => 0);
function get(p, scope) { p = p.trim(); if (p === 'true') return true; if (p === 'false') return false; let cur = scope; for (const part of p.split('.')) { if (cur && typeof cur === 'object' && part in cur) cur = cur[part]; else throw new Error('no value for ' + p); } return cur; }
function holes(t, s) { return t.replace(/\{\{([^}]+)\}\}/g, (m, p) => { const v = get(p, s); return typeof v === 'function' ? '' : String(v); }); }
function expand(t, s) {
  t = t.replace(/<sc-for list="\{\{([^}]+)\}\}" as="(\w+)"[^>]*>([\s\S]*?)<\/sc-for>/g, (m, l, as, b) => get(l, s).map((it) => expand(b, Object.assign({}, s, { [as]: it }))).join(''));
  t = t.replace(/<sc-if value="\{\{([^}]+)\}\}"[^>]*>([\s\S]*?)<\/sc-if>/g, (m, c, b) => (get(c, s) ? expand(b, s) : ''));
  return holes(t.replace(/\son[A-Z]\w*="\{\{[^}]+\}\}"/g, ''), s);
}
const c = new Component();
c.clock = Number(process.argv[2] || 3900);
c.playing = true;
// the strip of controls under the picture belongs to the motion board only
const cut = markup.indexOf('<div style="position: absolute; left: 0; top: 720px;');
const end = markup.lastIndexOf('</div>');
markup = markup.slice(0, cut) + markup.slice(end);
let html = expand(markup, c.renderVals());
html = html.replace('class="bm-root" style="position: relative; width: 1280px; height: 828px;', 'style="position: relative; width: 1280px; height: 720px;');
// what cannot be seen at this moment is left out of the still
html = html.replace(/<div class="[^"]*"[^>]*opacity: 0(?:;[^>]*)?"><\/div>\n?/g, '');
html = html.replace(/<div class="pn" style="position: absolute; left: 536px;[\s\S]*?<\/div>\n/, '');
html = html.replace(/<div class="pn" style="position: absolute; left: 440px; bottom: -[\s\S]*?<\/button>\n<\/div>\n/, '');
html = html.replace(/ transform-origin: [^;]*; transform: translate\(0px, 0px\) rotate\(0deg\) scale\(1\)/, '');
html = html.replace(/aria-label="A blocky forest clearing[^"]*"/, 'aria-label="A blocky forest clearing seen from the side. On the left a bear, a mage, a knight and an owl. On the right an armored boar, a goblin with a bomb and a wolf, each marked as a target."');
html = html.replace(/; transform: scale\(1, 1\); filter: none/g, '').replace(/; transform: scale\(1\)"/g, '"');
const out = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Battle: your turn, a skill picked</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n' + helmet + html +
  '</x-dc>\n<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":1280,"height":720}}\'>\nclass Component extends DCLogic {\nrenderVals() {\nreturn {};\n}\n}\n</script>\n</body>\n</html>\n';
if (/\{\{|<sc-/.test(html)) throw new Error('unfilled');
fs.writeFileSync('/home/claude/rpg-mockups/project/TestBattle.dc.html', out);
console.log('still written', out.length, 'bytes;', (html.match(/<div class="sp/g) || []).length, 'cut-outs');
