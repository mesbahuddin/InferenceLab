const fs = require('fs'), zlib = require('zlib');
const buf = fs.readFileSync('%USERPROFILE%/AppData/Local/Temp/rm0090.pdf');
const needle = process.argv[2] || 'USART2_RX';
const results = [];
let idx = 0;
const re = /\(((?:[^()\\]|\\.)*)\)\s*Tj|\[((?:[^\]\\]|\\.)*)\]\s*TJ/g;
while (true) {
  const s = buf.indexOf('stream', idx);
  if (s < 0) break;
  const e = buf.indexOf('endstream', s);
  if (e < 0) break;
  let start = s + 6;
  if (buf[start] === 0x0d) start++;
  if (buf[start] === 0x0a) start++;
  const raw = buf.slice(start, e);
  let text = null;
  try { text = zlib.inflateSync(raw).toString('latin1'); } catch (err) {
    try { text = zlib.inflateRawSync(raw.length > 2 ? raw : raw).toString('latin1'); } catch (e2) {}
  }
  idx = e + 9;
  if (!text) continue;
  let m;
  re.lastIndex = 0;
  while ((m = re.exec(text)) !== null) {
    const chunk = m[0];
    if (chunk.includes(needle)) {
      const printable = chunk.replace(/\\(\d{3})/g, (_, o) => String.fromCharCode(parseInt(o, 8)));
      results.push(printable.slice(0, 500));
      if (results.length > 10) { console.log(results.join('\n---\n')); process.exit(0); }
    }
  }
}
console.log('FOUND:', results.length);
if (results.length) console.log(results.join('\n---\n'));