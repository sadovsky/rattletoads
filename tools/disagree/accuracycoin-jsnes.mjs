// AccuracyCoin on jsnes: controller 1 from a pads file (our bit order), RAM $0000-$07FF at the end. Unproved tooling.
import fs from 'fs';
console.log('core: jsnes ' + JSON.parse(fs.readFileSync(process.env.JSNES_DIR + '/package.json')).version);
const jsnes = await import(process.env.JSNES_DIR + '/src/index.js');
const NES = jsnes.NES || jsnes.default.NES; const C = jsnes.Controller || jsnes.default.Controller;
const [rom, padsf, nstr, out] = process.argv.slice(2); const pads = fs.readFileSync(padsf); const n = parseInt(nstr);
let fb = null;
const nes = new NES({ onFrame: (b) => { fb = b; }, onAudioSample: () => {} });
nes.loadROM(fs.readFileSync(rom).toString('binary'));
const map = [[0, C.BUTTON_A], [1, C.BUTTON_B], [2, C.BUTTON_SELECT], [3, C.BUTTON_START], [4, C.BUTTON_UP], [5, C.BUTTON_DOWN], [6, C.BUTTON_LEFT], [7, C.BUTTON_RIGHT]];
let prev = 0;
for (let k = 0; k < n; k++) {
  const p = k < pads.length ? pads[k] : 0;
  for (const [bit, b] of map) { const on = (p >> bit) & 1, was = (prev >> bit) & 1; if (on && !was) nes.buttonDown(1, b); if (!on && was) nes.buttonUp(1, b); }
  prev = p; nes.frame();
}
fs.writeFileSync(out, Buffer.from(Array.from({ length: 2048 }, (_, a) => nes.cpu.mem[a])));
import('zlib').then((zlib) => {
  const raw = Buffer.alloc(240 * 769);
  for (let y = 0; y < 240; y++) for (let x = 0; x < 256; x++) { const v = fb[y * 256 + x], o = y * 769 + 1 + x * 3; raw[o] = v & 255; raw[o + 1] = (v >> 8) & 255; raw[o + 2] = (v >> 16) & 255; }
  const crc = (b) => { let c = ~0; for (const x of b) { c ^= x; for (let i = 0; i < 8; i++) c = (c >>> 1) ^ (0xEDB88320 & -(c & 1)); } return ~c >>> 0; };
  const chunk = (t, d) => { const l = Buffer.alloc(4); l.writeUInt32BE(d.length); const td = Buffer.concat([Buffer.from(t), d]); const c = Buffer.alloc(4); c.writeUInt32BE(crc(td)); return Buffer.concat([l, td, c]); };
  const ih = Buffer.alloc(13); ih.writeUInt32BE(256, 0); ih.writeUInt32BE(240, 4); ih[8] = 8; ih[9] = 2;
  fs.writeFileSync(out + '.png', Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
  console.log('frames ' + n);
});
