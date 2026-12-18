// The vision mixer. Same segment, same cuts, every time.
const hash = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h >>> 0) / 4294967296 }
export const panelAt = (seg, t) => { let r = null; for (const c of seg.cues) { if (c.s > t) break; if (c.do === 'show') r = { name: c.arg.split(' ')[0], p: seg.panels[c.arg.split(' ')[0]], at: c.s, mode: 'wall' }; if (c.do === 'hide') r = null } return r }
export function direct(seg) {
  const out = [], L = seg.lines.filter(l => l.who !== 'do'), at = k => seg.cues.find(c => c.do === k)?.s ?? null, cut = (s, cam, o = {}) => { s = Math.max(0, +s.toFixed(2)); const p = out.at(-1); if (p && s - p.s < 1.1 && !o.hard) return; if (p && p.cam === cam && !o.full && !p.full) return; if (p && s <= p.s) out.pop(); out.push({ s, cam, ...o }) }
  if (seg.kind === 'opening') return [{ s: 0, e: seg.drop, cam: 'wide', full: 'opening' }, { s: seg.drop, e: seg.drop + 3.4, cam: 'wide', full: 'logo' }, { s: seg.drop + 3.4, e: seg.dur, cam: 'push', full: 'ending' }]
  if (seg.kind === 'question') {                                              // the board is in the picture whenever it matters
    const go = at('clock'), z = at('close'), ans = at('reveal'); cut(0, hash(seg.id) < .35 ? 'push' : 'main'); cut(at('ask'), 'board', { hard: 1 }); cut(go - .1, 'main', { hard: 1 })
    const w = L.filter(l => l.s > go && l.e < z); if (w[1]) { cut(w[1].s - .2, hash(seg.id + 'w') < .5 ? 'close' : 'host'); cut(w[1].e + .35, 'main', { hard: 1 }) } cut(z - 9.2, 'board', { hard: 1 })
    cut(z - .1, 'button', { hard: 1 }); const H = L.filter(l => l.s > z && l.s < ans); if (H[1]) cut(H[1].s - .15, 'host'); if (H[2]) cut(H[2].s - .1, 'main', { hard: 1 }); if (H[3]) cut(H[3].s - .1, 'side'); if (H[4]) cut(H[4].s - .1, 'main', { hard: 1 }); const d = H.at(-1); if (d) cut(d.s - .1, 'slow', { hard: 1 }); cut(ans - .08, 'board', { hard: 1 })
    const A = L.filter(l => l.s > ans); if (A[0]) { const n = A[0].e - A[0].s; if (n > 3.2) cut(A[0].s + Math.min(2.6, n * .42), hash(seg.id + 'a') < .5 ? 'host' : 'main', { hard: 1 }) } if (A[1]) cut(A[1].s - .1, 'close')
  } else {
    cut(0, seg.kind === 'welcome' ? 'push' : seg.kind === 'news' ? 'slow' : 'main'); let n = 0
    const E = [...L.map((l, i) => ({ at: l.s, l, i })), ...seg.cues.map(c => ({ at: c.s, c }))].sort((a, b) => a.at - b.at); let P = false
    for (const e of E) { if (e.c) { const c = e.c; if (c.do === 'show') { P = true; cut(c.s, 'board', { hard: 1 }) } if (c.do === 'hide') { P = false; cut(c.s + .1, 'host') } if (c.do === 'cam') cut(c.s, c.arg, { hard: 1 }); if (c.do === 'beat' && +c.arg >= .8 && !P) cut(c.s + .05, 'close'); continue }
      const l = e.l, r = hash(seg.id + e.i), d = l.e - l.s; if (P) { if (l.look === 'cam') cut(l.s - .1, 'main'); else cut(l.s - .1, 'board'); continue } if (l.act === 'buzz') { cut(l.s - .1, 'button', { hard: 1 }); continue } if (l.mood === 'whisper' || l.mood === 'tender') cut(l.s - .1, 'close'); else if (n++ % 2 || d > 5) cut(l.s - .1, ['host', 'side', 'main', 'host', 'low'][Math.floor(r * 5)]); if (d > 6.5) cut(l.s + d * .55, r < .5 ? 'host' : 'main') } }
  return out.map((s, i) => ({ ...s, e: out[i + 1]?.s ?? seg.dur }))
}
export const shotAt = (S, t) => { let a = S[0]; for (const s of S) if (s.s <= t) a = s; return a }
