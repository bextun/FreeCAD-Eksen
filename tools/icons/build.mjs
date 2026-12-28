// Writes data/icons.json: SVG bodies with {n0}…{ln} placeholders (colours are filled in by the theme) and line icons.
// Usage: node build.mjs [sheet.html]   (the second form also writes a contact sheet to look at)
import {writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {SEM, T, U} from './base.mjs';
import {MORE} from './more.mjs';
import {LINES} from './lines.mjs';
const sym = Object.fromEntries(['n', 'add', 'cut', 'mod', 'ref'].map(k => [k, [0, 1, 2].map(i => `{${k}${i}}`)])); sym.ln = '{ln}';
const tools = {...T, ...MORE}, out = {tools: {}, lines: {...U, ...LINES}};
// line icons that would hide behind a tool icon of the same name
for (const [a, b] of Object.entries({nokta: 'uc_nokta', kes: 'makas', bag: 'zincir', liste: 'satirlar', kesit: 'kesit_ince', halka: 'cember'})) { out.lines[b] = out.lines[a]; delete out.lines[a]; }
for (const n in out.lines) if (n in tools) throw Error('name used twice: ' + n);
for (const [n, f] of Object.entries(tools)) {
  const svg = f(sym).replace(/(\d+\.\d*?)0+(?=\D)/g, '$1').replace(/\.(?=\D)/g, m => m).replace(/(\d)\.(?=[^\d])/g, '$1');
  if (/undefined|NaN/.test(svg)) throw Error('broken icon: ' + n);
  out.tools[n] = svg;
}
writeFileSync(fileURLToPath(new URL('../../Eksen/freecad/eksen/data/icons.json', import.meta.url)), JSON.stringify(out));
console.log(Object.keys(out.tools).length, 'tool icons,', Object.keys(out.lines).length, 'line icons');
if (process.argv[2]) {
  const col = (svg, m) => svg.replace(/\{(\w+?)(\d?)\}/g, (_, k, i) => i === '' ? SEM[m][k] : SEM[m][k][+i]);
  const cell = (n, m) => `<div class=c><svg width=44 height=44 viewBox="0 0 24 24">${col(out.tools[n], m)}</svg><svg width=22 height=22 viewBox="0 0 24 24">${col(out.tools[n], m)}</svg><b>${n}</b></div>`;
  const line = n => `<div class="c l"><svg width=26 height=26 viewBox="0 0 24 24"><path d="${out.lines[n]}" fill=none stroke=currentColor stroke-width=1.7 stroke-linecap=round stroke-linejoin=round /></svg><b>${n}</b></div>`;
  const names = Object.keys(out.tools).filter(n => process.argv[3] !== 'new' || n in MORE);
  writeFileSync(process.argv[2], `<style>body{margin:0;font:10px Inter}.p{display:grid;grid-template-columns:repeat(14,1fr);gap:4px;padding:10px}.c{display:flex;flex-direction:column;align-items:center;gap:3px;padding:5px 0}.c.l{padding:3px 0}b{font-weight:500;font-size:9px}#d{background:#1A1D20;color:#F2F4F5}#a{background:#fff;color:#17191A}</style>`
    + ['dark', 'light'].map(m => `<div class=p id=${m === 'dark' ? 'd' : 'a'}>${names.map(n => cell(n, m)).join('')}${Object.keys(out.lines).map(line).join('')}</div>`).join(''));
}
