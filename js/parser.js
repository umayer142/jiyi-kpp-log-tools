// JIYI K++ log parser: ArduPilot DataFlash, every byte XOR 0x37, message header 0x00 0xFF.
// Also accepts plain ArduPilot logs (0xA3 0x95) for convenience.
(function (g) {
  const SIZES = { b:1,B:1,h:2,H:2,i:4,I:4,f:4,d:8,n:4,N:16,Z:64,c:2,C:2,e:4,E:4,L:4,M:1,q:8,Q:8,a:64 };
  const SCALE = { c:0.01, C:0.01, e:0.01, E:0.01, L:1e-7 };

  function detect(u8) {
    // count candidate headers in the first 64 KB
    const n = Math.min(u8.length - 2, 65536);
    let x = 0, p = 0;
    for (let i = 0; i < n; i++) {
      if ((u8[i] ^ 0x37) === 0x00 && (u8[i+1] ^ 0x37) === 0xFF && (u8[i+2] ^ 0x37) === 0x80) x++;
      if (u8[i] === 0xA3 && u8[i+1] === 0x95 && u8[i+2] === 0x80) p++;
    }
    if (x >= p && x > 0) return { xor: 0x37, h1: 0x00, h2: 0xFF, kind: 'K++ (XOR 0x37)' };
    if (p > 0) return { xor: 0, h1: 0xA3, h2: 0x95, kind: 'ArduPilot' };
    return null;
  }

  function str(u8, off, len) {
    let s = '';
    for (let i = 0; i < len; i++) { const c = u8[off+i]; if (c === 0) break; s += String.fromCharCode(c); }
    return s;
  }

  function parse(buffer) {
    const raw = new Uint8Array(buffer);
    const info = detect(raw);
    if (!info) throw new Error('UNKNOWN_FORMAT');
    let u8 = raw;
    if (info.xor) { u8 = new Uint8Array(raw.length); for (let i = 0; i < raw.length; i++) u8[i] = raw[i] ^ info.xor; }
    const dv = new DataView(u8.buffer);
    const fmts = { 128: { name: 'FMT', len: 89, fmt: 'BBnNZ', cols: ['Type','Length','Name','Format','Columns'] } };
    const msgs = {};          // name -> array of objects
    const order = [];         // [name, index] in file order for timeline
    let i = 0, skipped = 0;
    const n = u8.length;
    while (i + 3 <= n) {
      if (u8[i] !== info.h1 || u8[i+1] !== info.h2) { i++; skipped++; continue; }
      const t = u8[i+2], f = fmts[t];
      if (!f || i + f.len > n) { i++; skipped++; continue; }
      let off = i + 3, ok = true;
      const o = {};
      for (let k = 0; k < f.fmt.length; k++) {
        const c = f.fmt[k], col = f.cols[k] || ('f' + k);
        let v;
        switch (c) {
          case 'b': v = dv.getInt8(off); break;
          case 'B': case 'M': v = dv.getUint8(off); break;
          case 'h': case 'c': v = dv.getInt16(off, true); break;
          case 'H': case 'C': v = dv.getUint16(off, true); break;
          case 'i': case 'e': case 'L': v = dv.getInt32(off, true); break;
          case 'I': case 'E': v = dv.getUint32(off, true); break;
          case 'f': v = dv.getFloat32(off, true); break;
          case 'd': v = dv.getFloat64(off, true); break;
          case 'q': v = Number(dv.getBigInt64(off, true)); break;
          case 'Q': v = Number(dv.getBigUint64(off, true)); break;
          case 'n': case 'N': case 'Z': v = str(u8, off, SIZES[c]); break;
          case 'a': v = []; for (let j = 0; j < 32; j++) v.push(dv.getInt16(off + 2*j, true)); break;
          default: ok = false;
        }
        if (!ok) break;
        if (SCALE[c]) v = v * SCALE[c];
        o[col] = v;
        off += SIZES[c];
      }
      if (!ok) { i++; skipped++; continue; }
      if (t === 128) {
        fmts[o.Type] = { name: o.Name, len: o.Length, fmt: o.Format, cols: o.Columns ? o.Columns.split(',') : [] };
      }
      (msgs[f.name] || (msgs[f.name] = [])).push(o);
      order.push([f.name, msgs[f.name].length - 1]);
      i += f.len;
    }
    const formats = {};
    for (const k in fmts) formats[fmts[k].name] = fmts[k];
    return { info, msgs, order, formats, skipped, bytes: raw.length };
  }

  g.KPPParser = { parse };
  if (typeof module !== 'undefined') module.exports = g.KPPParser;
})(typeof window !== 'undefined' ? window : globalThis);
