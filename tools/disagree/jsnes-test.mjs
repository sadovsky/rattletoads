// Runs a blargg test ROM on jsnes (no input). Reads $6000 (status, DE B0 61, text); if the ROM has no
// $6000 result, reads the nametable text instead. Status $81 (press Reset): jsnes has no Reset button,
// so the CPU's reset interrupt is requested (cpu.requestIrq(IRQ_RESET)) and that is reported.
// Unproved tooling. JSNES_DIR=<node_modules/jsnes> node jsnes-test.mjs ROM FRAMES
import fs from 'fs';
console.log('core: jsnes ' + JSON.parse(fs.readFileSync(process.env.JSNES_DIR + '/package.json')).version);
const jsnes = await import(process.env.JSNES_DIR + '/src/index.js');
const NES = jsnes.NES || jsnes.default.NES;
const rom = fs.readFileSync(process.argv[2]); const n = parseInt(process.argv[3]);
const nes = new NES({ onFrame: () => {}, onAudioSample: () => {} });
try { nes.loadROM(rom.toString('binary')); } catch (e) { console.log('load error: ' + e.message); process.exit(4); }
const rd = (a) => nes.mmap.load(a);
const sig = () => rd(0x6001) == 0xDE && rd(0x6002) == 0xB0 && rd(0x6003) == 0x61;
const ntLines = () => { const p = nes.ppu; const out = []; for (let r = 0; r < 30; r++) { let s = ''; for (let c = 0; c < 32; c++) { const b = p.vramMem[p.vramMirrorTable[0x2000 + r * 32 + c]]; s += (b >= 32 && b < 127) ? String.fromCharCode(b) : ' '; } out.push(s); } return out; };
const ACCEPT = (process.env.ACCEPT || '').split(',').filter(x => x); const CODES = process.env.CODES == '1';
const ntVerdict = () => {
  for (const shift of [0, 32]) {
    const p = nes.ppu; const L = [];
    for (let r = 0; r < 30; r++) { let s = ''; for (let c = 0; c < 32; c++) { const b = p.vramMem[p.vramMirrorTable[0x2000 + r * 32 + c]] + shift; s += (b >= 32 && b < 127) ? String.fromCharCode(b) : ' '; } L.push(s); }
    const h = L.filter(l => /passed|failed/i.test(l)); if (h.length) return h[h.length - 1].trim();
    if (ACCEPT.length) { const c = L.flatMap(l => l.match(/\b[0-9A-F]{8}\b/g) || []); if (c.length) { const x = c[c.length - 1]; return ACCEPT.includes(x) ? 'Passed (prints ' + x + ', accepted)' : 'Failed (prints ' + x + ', accepts ' + ACCEPT.join('/') + ')'; } }
    if (CODES) { const c = L.map(l => l.match(/^\s*\$([0-9A-F]{2})\s*$/)).filter(m => m); if (c.length) { const x = c[c.length - 1][1]; return x == '01' ? 'Passed ($01)' : 'Failed (code $' + x + ')'; } }
  }
  return null;
};
let k = 0, done = 0, reset = false, last = null, same = 0, seen80 = false;
for (k = 0; k < n; k++) {
  try { nes.frame(); } catch (e) { console.log('crash at frame ' + k + ': ' + e.message); process.exit(5); }
  if (sig() && rd(0x6000) == 0x80) seen80 = true;
  if (k % 30 != 29) continue;
  if (sig() && rd(0x6000) == 0x81 && !reset) { nes.cpu.requestIrq(nes.cpu.IRQ_RESET); reset = true; }
  if (sig() && rd(0x6000) < 0x80 && seen80) { if (++done == 2) break; continue; }
  if (!sig()) { const v = ntVerdict(); if (v && v == last) { if (++same >= 2) break; } else same = 0; last = v; }
}
const tag = reset ? ' (after CPU reset interrupt)' : '';
if (sig() && (!seen80 || rd(0x6000) >= 0x80 || done < 2)) { console.log('no result (status ' + rd(0x6000).toString(16) + ', $80 ' + (seen80 ? 'seen' : 'never seen') + ')'); process.exit(3); }
if (sig()) {
  let t = ''; for (let a = 0x6004; a < 0x6100; a++) { const b = rd(a); if (b == 0) break; t += String.fromCharCode(b); }
  const lines = t.trim().split('\n');
  console.log('status ' + rd(0x6000).toString(16).padStart(2, '0') + ' frames ' + (k + 1) + tag + ' | ' + lines[lines.length - 1]);
} else console.log('frames ' + (k + 1) + ' | ' + (last ? 'screen: ' + last : 'not read'));
