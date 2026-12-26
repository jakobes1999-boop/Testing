// Tastatur, mus, to berøringsspaker og USB-fjernkontroll. Gir spakstillinger fra -1 til 1 og gass fra 0 til 1.
const klem = (v, a, b) => v < a ? a : v > b ? b : v;
export class Styring {
  constructor(el, valg) { this.el = el; this.v = valg; this.t = new Set(); this.s = { roll: 0, stig: 0, gir: 0, gass: 0, klaff: 0, trim: 0 }; this.mus = { x: 0, y: 0 }; this.bv = {}; this.hendelse = () => {}; this.se = { x: 0, y: 0, dra: null }; this.aktiv = false;
    addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; const k = e.code; if (/^(Arrow|Space|Page)/.test(k) && this.aktiv) e.preventDefault(); if (e.repeat) return; this.t.add(k); this.hendelse(k, e); });
    addEventListener('keyup', e => this.t.delete(e.code)); addEventListener('blur', () => { this.t.clear(); this.hendelse('blur'); });
    el.addEventListener('pointermove', e => { if (e.pointerType == 'touch') return; const w = innerWidth, h = innerHeight, r = Math.min(w, h) * .36; if (this.se.dra) { this.se.x = klem(this.se.x - e.movementX * .25, -170, 170); this.se.y = klem(this.se.y - e.movementY * .25, -80, 80); return; } let x = (e.clientX - w / 2) / r, y = (e.clientY - h / 2) / r; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } this.mus.x = x; this.mus.y = y; });
    el.addEventListener('pointerdown', e => { if (e.pointerType == 'touch') { if (this.aktiv && this.v.styring != 'touch') this.metode('touch'); return; } if (e.button == 2) { this.se.dra = 1; el.setPointerCapture(e.pointerId); } else if (e.button == 1) { e.preventDefault(); this.hendelse('KeyC'); } }); el.addEventListener('pointerup', e => { if (e.button == 2) { this.se.dra = null; this.se.x = this.se.y = 0; } }); el.addEventListener('contextmenu', e => e.preventDefault());
    el.addEventListener('wheel', e => { if (!this.aktiv) return; e.preventDefault(); this.s.gass = klem(this.s.gass - Math.sign(e.deltaY) * Math.min(Math.abs(e.deltaY) / 100, 1) * .06, 0, 1); }, { passive: false });
    this.lagSpaker();
  }
  lagSpaker() {
    const ny = (id, x) => { const d = document.createElement('div'); d.className = 'spak ' + id; d.innerHTML = '<i></i><b></b>'; document.body.append(d); const k = d.querySelector('b'), st = { x: 0, y: id == 'v' ? 1 : 0, id: null, d, k }; this.bv[id] = st;
      const flytt = e => { const r = d.getBoundingClientRect(), R = r.width / 2 - 8; st.x = klem((e.clientX - r.left - r.width / 2) / R, -1, 1); st.y = klem((e.clientY - r.top - r.height / 2) / R, -1, 1); this.tegnSpak(st); };
      d.addEventListener('pointerdown', e => { e.preventDefault(); st.id = e.pointerId; try { d.setPointerCapture(e.pointerId); } catch (_) {} this.metode('touch'); flytt(e); }); d.addEventListener('pointermove', e => { if (e.pointerId === st.id) flytt(e); });
      const slipp = e => { if (e.pointerId !== st.id) return; st.id = null; st.x = 0; if (id == 'h') st.y = 0; this.tegnSpak(st); }; d.addEventListener('pointerup', slipp); d.addEventListener('pointercancel', slipp); this.tegnSpak(st); }; ny('v'); ny('h');
    document.addEventListener('touchmove', e => { if (this.aktiv && e.cancelable) e.preventDefault(); }, { passive: false });
  }
  tegnSpak(s) { const R = 50; s.k.style.transform = `translate(${s.x * R}%,${s.y * R}%)`; }
  metode(m) { if (this.v.styring != m) { this.v.styring = m; this.hendelse('metode'); } }
  nullstill(g = 0) { Object.assign(this.s, { roll: 0, stig: 0, gir: 0, gass: g, klaff: 0, trim: 0 }); this.bv.v.y = 1 - 2 * g; this.tegnSpak(this.bv.v); }
  les(dt) {
    const T = this.t, s = this.s, ned = (...k) => k.some(q => T.has(q)) ? 1 : 0, inv = this.v.snu ? -1 : 1;
    const glid = (n, m) => { const c = s[n], opp = Math.abs(m) > Math.abs(c) && m * c >= 0, f = (opp ? 2.6 : 6.5) * dt; s[n] = c + klem(m - c, -f, f); };
    const kr = ned('ArrowRight') - ned('ArrowLeft'), ks = (ned('ArrowDown') - ned('ArrowUp')) * inv, kg = ned('KeyD') - ned('KeyA'), fin = ned('ShiftLeft', 'ShiftRight') ? .4 : 1;
    if ((kr || ks) && this.v.styring != 'tast') this.metode('tast');
    s.gass = klem(s.gass + (ned('KeyW', 'PageUp') - ned('KeyS', 'PageDown')) * dt * .85, 0, 1); if (T.has('KeyX')) s.gass = 0; s.trim = klem(s.trim + (ned('KeyE') - ned('KeyQ')) * dt * 2.5, -8, 8);
    const m = this.v.styring; if (m == 'mus') { const d = (x, z = .04) => Math.abs(x) < z ? 0 : (x - Math.sign(x) * z) / (1 - z); const L = Math.min(1, dt * 14); s.roll += (d(this.mus.x) - s.roll) * L; s.stig += (d(-this.mus.y) * inv - s.stig) * L; glid('gir', kg); }
    else if (m == 'touch') { const h = this.bv.h, v = this.bv.v, L = Math.min(1, dt * 18); s.roll += (h.x - s.roll) * L; s.stig += (h.y * inv - s.stig) * L; s.gir += ((Math.abs(v.x) > .16 ? v.x : 0) - s.gir) * L; s.gass = klem((1 - v.y) / 2 * 1.04 - .02, 0, 1); }
    else if (m == 'usb') this.usb(s, inv); else { glid('roll', kr * fin); glid('stig', ks * fin); glid('gir', kg * fin); }
    if (m != 'usb' && navigator.getGamepads) { for (const g of navigator.getGamepads()) if (g && g.connected && g.axes.some((a, i) => Math.abs(a - ((this.g0 = this.g0 || {})[g.index] = this.g0[g.index] || g.axes.slice())[i]) > .5)) { this.metode('usb'); break; } }
    if (m != 'touch' && this.bv.v.id === null) { this.bv.v.y = 1 - 2 * s.gass; } return s;
  }
  usb(s, inv) {
    const g = [...navigator.getGamepads()].find(q => q && q.connected && q.axes.length >= 2); if (!g) return; const a = g.axes, d = x => Math.abs(x) < .05 ? 0 : x;
    if (g.mapping == 'standard') { s.roll = d(a[2] || 0); s.stig = d(a[3] || 0) * inv; s.gir = d(a[0]); const t = (g.buttons[7] ? g.buttons[7].value : 0) - (g.buttons[6] ? g.buttons[6].value : 0); s.gass = klem(s.gass + (Math.abs(a[1]) > .1 ? -a[1] * .012 : 0) + t * .015, 0, 1); const kn = (i, k) => { const n = g.buttons[i] && g.buttons[i].pressed; if (n && !(this.kn || {})[i]) this.hendelse(k); (this.kn = this.kn || {})[i] = n; }; kn(0, 'KeyF'); kn(3, 'KeyC'); kn(1, 'KeyR'); kn(9, 'KeyP'); }
    else { s.roll = d(a[0]); s.stig = -d(a[1]) * inv; s.gass = klem((a[2] + 1) / 2, 0, 1); s.gir = d(a[3] || 0); }   // fjernkontroll i USB-modus: rulling, høyde, gass, sideror
  }
}
