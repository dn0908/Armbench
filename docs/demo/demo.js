/* Poster demo: plain canvas, no libraries. Data comes from data.js (var DEMO_DATA). */
(function () {
"use strict";
var D = DEMO_DATA, N = D.meta.n_sims;
var COL = { ga: "#4d4d4d", botorch: "#0b3d91", sansga: "#6fa8e0", feas: "#1f6fe0", red: "#c0392b", green: "#1e8e4e", ink: "#1a1d23", mute: "#586070", line: "#dfe3ea" };
var FONT = "12px Inter, system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif";
function $(id) { return document.getElementById(id); }
function fit(cv, aspect, minH) {                        // HiDPI canvas sized to its CSS width
  var w = cv.clientWidth || 300, h = Math.max(minH || 0, Math.round(w * aspect)), r = window.devicePixelRatio || 1;
  if (cv._w !== w || cv._h !== h || cv._r !== r) { cv.width = Math.round(w * r); cv.height = Math.round(h * r); cv.style.height = h + "px"; cv._w = w; cv._h = h; cv._r = r; }
  var g = cv.getContext("2d"); g.setTransform(cv._r, 0, 0, cv._r, 0, 0); g.clearRect(0, 0, w, h); g.font = FONT; return { g: g, w: w, h: h };
}
function lerp(a, b, t) { return a + (b - a) * t; }
function rgb(h) { return [parseInt(h.substr(1, 2), 16), parseInt(h.substr(3, 2), 16), parseInt(h.substr(5, 2), 16)]; }
var SAG0 = rgb("#ffe7a0"), SAG1 = rgb("#5b2a00");
function sagColor(t) { t = Math.max(0, Math.min(1, t)); return "rgb(" + [0, 1, 2].map(function (i) { return Math.round(lerp(SAG0[i], SAG1[i], t)); }).join(",") + ")"; }
function fmt(v, d) { return v == null ? "never" : (+v).toFixed(d == null ? 3 : d); }

/* =============== 1. Watch the search =============== */
var TASK_TAKE = {
  easy_mj: "Easy task: BoTorch outperforms the tuned GA at every budget (10 of 10 seeds, Holm p = 0.01) and reaches the GA's 200-simulation quality after about 63 simulations.",
  medium_mj: "Medium task: the model-based methods are slightly ahead early (about 0.03 lower HV gap at 50–100 simulations) but the gap to the tuned GA is not statistically significant, and it closes by 200 simulations.",
  spatial: "Spatial task: BoTorch is worse than the tuned GA from 200 simulations on (gap 0.230 vs 0.170, Holm p = 0.01) on a task where about 7% of random designs are invalid. Modeling feasibility separately reverses this (0.123, better in 8 of 10 seeds)."
};
var W = { task: "easy_mj", a: "botorch", b: "ga", k: 1, playing: false, last: 0, acc: 0 };
var wc = { a: $("w-ca"), b: $("w-cb"), h: $("w-ch") };
function methodsOf(t) { return D.search[t].methods; }
function fillMethodSelects() {
  var ms = methodsOf(W.task), keys = Object.keys(ms);
  ["w-a", "w-b"].forEach(function (id) { var s = $(id); s.innerHTML = ""; keys.forEach(function (k) { var o = document.createElement("option"); o.value = k; o.textContent = ms[k].label; s.appendChild(o); }); });
  if (!ms[W.a]) W.a = "botorch"; if (!ms[W.b]) W.b = "ga";
  if (W.task === "spatial") { W.a = "botorch"; W.b = "feas"; }                 // the story of this task
  $("w-a").value = W.a; $("w-b").value = W.b;
}
function ranges(t) {                                  // fixed axes per task over all methods (valid designs only)
  var ms = methodsOf(t), ymax = 0, smin = 1e9, smax = 0;
  Object.keys(ms).forEach(function (k) { ms[k].F.forEach(function (f, i) { if (ms[k].invalid[i]) return; ymax = Math.max(ymax, f[1]); smin = Math.min(smin, f[2]); smax = Math.max(smax, f[2]); }); });
  return { ymax: Math.ceil(ymax / 5) * 5 || 5, lmin: Math.log10(Math.max(smin, 1e-3)), lmax: Math.log10(smax) };
}
function frontAt(m, k) {                              // 2-D non-dominated step line (reach miss vs torque) among valid designs 1..k
  var pts = [], i; for (i = 0; i < k; i++) if (!m.invalid[i]) pts.push([m.F[i][0], m.F[i][1]]);
  pts.sort(function (p, q) { return p[0] - q[0] || p[1] - q[1]; });
  var out = [], best = 1e18; pts.forEach(function (p) { if (p[1] < best) { out.push(p); best = p[1]; } }); return out;
}
function drawScatter(cv, key) {
  var s = fit(cv, 0.82, 230), g = s.g, m = methodsOf(W.task)[key], R = ranges(W.task), k = W.k;
  var L = 46, Rr = 34, T = 8, B = 38, pw = s.w - L - Rr, ph = s.h - T - B;
  function X(v) { return L + v * pw; } function Y(v) { return T + ph - Math.min(v, R.ymax) / R.ymax * ph; }
  g.strokeStyle = COL.line; g.lineWidth = 1; g.fillStyle = COL.mute; g.textAlign = "right"; g.textBaseline = "middle";
  var step = R.ymax <= 20 ? 5 : R.ymax <= 40 ? 10 : 20, v;
  for (v = 0; v <= R.ymax; v += step) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(L + pw, Y(v)); g.stroke(); g.fillText(v, L - 6, Y(v)); }
  g.textAlign = "center"; g.textBaseline = "top"; [0, .25, .5, .75, 1].forEach(function (x) { g.fillText(Math.round(x * 100) + "%", X(x), T + ph + 5); });
  g.fillText("targets missed →  (reach miss)", L + pw / 2 - 10, T + ph + 20);
  g.save(); g.translate(11, T + ph / 2); g.rotate(-Math.PI / 2); g.textAlign = "center"; g.fillText("peak torque (N·m)", 0, 0); g.restore();
  g.fillStyle = COL.red; g.textAlign = "right"; g.textBaseline = "top"; g.fillText("invalid", s.w - 2, T + ph + 20);
  g.strokeStyle = "#f0c9c4"; g.beginPath(); g.moveTo(s.w - Rr + 2, T); g.lineTo(s.w - Rr + 2, T + ph); g.stroke();
  var i, nInv = 0;
  for (i = 0; i < k; i++) {
    var f = m.F[i];
    if (m.invalid[i]) { nInv++; var cx = s.w - Rr / 2 - 2 + ((i * 37) % 17 - 8) * 0.9, cy = T + 8 + ((i * 53) % 100) / 100 * (ph - 16); g.strokeStyle = COL.red; g.lineWidth = 1.6; g.beginPath(); g.moveTo(cx - 3, cy - 3); g.lineTo(cx + 3, cy + 3); g.moveTo(cx + 3, cy - 3); g.lineTo(cx - 3, cy + 3); g.stroke(); continue; }
    var t = (Math.log10(Math.max(f[2], 1e-3)) - R.lmin) / (R.lmax - R.lmin || 1);
    g.fillStyle = sagColor(t); g.globalAlpha = i === k - 1 ? 1 : .85; g.strokeStyle = i === k - 1 ? COL.ink : "rgba(0,0,0,.25)"; g.lineWidth = i === k - 1 ? 2 : .6;
    g.beginPath(); g.arc(X(f[0]), Y(f[1]), i === k - 1 ? 6 : 3.6, 0, 7); g.fill(); g.stroke(); g.globalAlpha = 1;
  }
  var fr = frontAt(m, k); g.strokeStyle = COL[key]; g.lineWidth = 2.2; g.beginPath();
  fr.forEach(function (p, j) { if (j === 0) g.moveTo(X(p[0]), Y(p[1])); else { g.lineTo(X(p[0]), Y(fr[j - 1][1])); g.lineTo(X(p[0]), Y(p[1])); } }); if (fr.length) g.lineTo(X(1), Y(fr[fr.length - 1][1])); g.stroke();
  g.fillStyle = COL.mute; g.textAlign = "left"; g.fillText("deflection:", L + 4, T + 4); for (i = 0; i < 40; i++) { g.fillStyle = sagColor(i / 39); g.fillRect(L + 66 + i * 2, T + 3, 2, 10); }
  g.fillStyle = COL.mute; g.fillText("low → high (log)", L + 152, T + 4);
  return { nInv: nInv, best: fr, gap: m.gap0[k - 1], mean: m.mean[k - 1] };
}
function drawGapChart() {
  var s = fit(wc.h, 0.46, 190), g = s.g, ms = methodsOf(W.task), L = 44, Rr = 14, T = 8, B = 42, pw = s.w - L - Rr, ph = s.h - T - B, k = W.k;
  var ymax = 0.6; function X(i) { return L + (i - 1) / (N - 1) * pw; } function Y(v) { return T + ph - Math.max(0, Math.min(v, ymax)) / ymax * ph; }
  g.strokeStyle = COL.line; g.fillStyle = COL.mute; g.lineWidth = 1; g.textAlign = "right"; g.textBaseline = "middle";
  [0, .1, .2, .3, .4, .5, .6].forEach(function (v) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(L + pw, Y(v)); g.stroke(); g.fillText(v.toFixed(1), L - 6, Y(v)); });
  g.textAlign = "center"; g.textBaseline = "top"; [1, 50, 100, 150, 200].forEach(function (x) { g.fillText(x, X(x), T + ph + 5); }); g.fillText("simulations", L + pw / 2, T + ph + 23);
  g.save(); g.translate(11, T + ph / 2); g.rotate(-Math.PI / 2); g.textBaseline = "middle"; g.fillText("HV gap", 0, 0); g.restore();
  [W.a, W.b].forEach(function (key, idx) {
    var m = ms[key], i; if (!m) return;
    g.fillStyle = COL[key]; g.globalAlpha = .12; g.beginPath(); for (i = 1; i <= N; i++) g.lineTo(X(i), Y(m.hi[i - 1])); for (i = N; i >= 1; i--) g.lineTo(X(i), Y(m.lo[i - 1])); g.closePath(); g.fill(); g.globalAlpha = 1;
    g.strokeStyle = COL[key]; g.lineWidth = 1.4; g.setLineDash([5, 4]); g.beginPath(); for (i = 1; i <= N; i++) { if (i === 1) g.moveTo(X(i), Y(m.mean[i - 1])); else g.lineTo(X(i), Y(m.mean[i - 1])); } g.stroke(); g.setLineDash([]);
    g.lineWidth = 2.4; g.beginPath(); for (i = 1; i <= k; i++) { if (i === 1) g.moveTo(X(i), Y(m.gap0[i - 1])); else g.lineTo(X(i), Y(m.gap0[i - 1])); } g.stroke();
    g.fillStyle = COL[key]; g.beginPath(); g.arc(X(k), Y(m.gap0[k - 1]), 4.5, 0, 7); g.fill();
  });
  g.strokeStyle = "rgba(0,0,0,.35)"; g.lineWidth = 1; g.beginPath(); g.moveTo(X(k), T); g.lineTo(X(k), T + ph); g.stroke();
}
function renderWatch() {
  var ms = methodsOf(W.task), ia = drawScatter(wc.a, W.a), ib = drawScatter(wc.b, W.b);
  $("w-ta").textContent = ms[W.a].label; $("w-tb").textContent = ms[W.b].label; $("w-swa").style.background = COL[W.a]; $("w-swb").style.background = COL[W.b];
  function ro(i, m) { var lastBest = i.best.length ? "best reach-vs-torque trade-offs: " + i.best.length + " designs" : ""; return "HV gap " + i.gap.toFixed(3) + " · invalid " + i.nInv + " of " + W.k + " · " + lastBest; }
  $("w-ra").textContent = ro(ia, ms[W.a]); $("w-rb").textContent = ro(ib, ms[W.b]);
  $("w-k").textContent = "simulation " + W.k + " / " + N; $("w-slider").value = W.k; drawGapChart();
  $("w-take").textContent = TASK_TAKE[W.task];
}
function wTick(ts) {
  if (!W.playing) return; if (!W.last) W.last = ts; W.acc += (ts - W.last) / 1000 * (+$("w-speed").value); W.last = ts;
  var adv = Math.floor(W.acc); if (adv > 0) { W.acc -= adv; W.k = Math.min(N, W.k + adv); renderWatch(); if (W.k >= N) { wStop(); return; } }
  requestAnimationFrame(wTick);
}
function wStart() { if (W.k >= N) W.k = 1; W.playing = true; W.last = 0; W.acc = 0; $("w-play").textContent = "Pause"; requestAnimationFrame(wTick); }
function wStop() { W.playing = false; $("w-play").textContent = "Play"; }
$("w-play").onclick = function () { W.playing ? wStop() : wStart(); };
$("w-reset").onclick = function () { wStop(); W.k = 1; renderWatch(); wStart(); };
$("w-slider").oninput = function () { W.k = +this.value; renderWatch(); };
$("w-task").onchange = function () { W.task = this.value; fillMethodSelects(); W.k = 1; wStop(); renderWatch(); };
$("w-a").onchange = function () { W.a = this.value; renderWatch(); };
$("w-b").onchange = function () { W.b = this.value; renderWatch(); };
fillMethodSelects(); W.k = 60; renderWatch();

/* =============== 2. Meet the arm =============== */
var A = { task: "easy_mj", sel: 0, t: 0, playing: false, last: 0, designs: [], hits: {} };
function mergedDesigns(task) {                          // merge duplicate designs that carry several labels
  var out = [], seen = {}; D.arms[task].designs.forEach(function (d) { if (seen[d.sim] != null) { out[seen[d.sim]].label += " / " + d.label; } else { seen[d.sim] = out.length; out.push(JSON.parse(JSON.stringify(d))); } }); return out;
}
function minjerk(u) { return 10 * u * u * u - 15 * u * u * u * u + 6 * u * u * u * u * u; }
function waypoints(d) { var w = [d.q_home]; d.order.forEach(function (ti) { w.push(d.q["" + ti]); }); w.push(d.q_home); return w; }
function fk(d, q) {                                     // planar chain, angles accumulate about -y (x forward, z up)
  var x = d.base_x, z = D.arms[A.task].shoulder_h, c = 0, pts = [[x, z]], i;
  for (i = 0; i < d.lengths.length; i++) { c += q[i]; x += d.lengths[i] * Math.cos(c); z += d.lengths[i] * Math.sin(c); pts.push([x, z]); } return pts;
}
function loadArm(task) {
  A.task = task; A.designs = mergedDesigns(task); A.sel = 0; $("a-easy").setAttribute("aria-pressed", task === "easy_mj"); $("a-medium").setAttribute("aria-pressed", task === "medium_mj");
  var l = $("a-list"); l.innerHTML = ""; A.designs.forEach(function (d, i) { var b = document.createElement("button"); b.className = "chip"; b.textContent = d.label; b.style.fontSize = "13px"; b.onclick = function () { selectArm(i, true); }; l.appendChild(b); });
  selectArm(0, true);
}
function selectArm(i, play) {
  A.sel = i; var d = A.designs[i]; Array.prototype.forEach.call($("a-list").children, function (b, j) { b.setAttribute("aria-pressed", j === i); });
  $("a-title").textContent = d.label + " · found at simulation " + d.sim;
  $("s-miss").textContent = (d.reached.length - d.n_reached) + " of " + d.reached.length; $("s-tq").textContent = d.F[1].toFixed(1); $("s-sag").textContent = d.F[2].toFixed(1); $("s-now").textContent = "0.0";
  $("a-take").textContent = d.n_reached + " of " + d.reached.length + " targets reached with " + d.lengths.length + " links, link lengths " + d.lengths.map(function (v) { return (v * 100).toFixed(0); }).join(" / ") + " cm. " +
    (d.F[0] > 0.5 ? "A light, low-torque arm that cannot reach most targets (red)." : d.F[0] === 0 ? "Reaches every target, at the price of the highest torque." : "A trade-off between reach, torque and tip deflection.");
  A.t = 0; A.hits = {}; drawFront(); drawArm(); if (play) aStart();
}
function drawFront() {
  var s = fit($("a-front"), 0.78, 220), g = s.g, ds = A.designs, L = 44, Rr = 14, T = 12, B = 34, pw = s.w - L - Rr, ph = s.h - T - B, ymax = 0, sg = 0;
  ds.forEach(function (d) { ymax = Math.max(ymax, d.F[1]); sg = Math.max(sg, d.F[2]); }); ymax = Math.ceil(ymax / 5) * 5 + 2;
  function X(v) { return L + (1 - v) * pw * 0 + v * pw; } function Y(v) { return T + ph - v / ymax * ph; }
  g.strokeStyle = COL.line; g.fillStyle = COL.mute; g.textAlign = "right"; g.textBaseline = "middle"; g.lineWidth = 1;
  for (var v = 0; v <= ymax; v += 5) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(L + pw, Y(v)); g.stroke(); g.fillText(v, L - 6, Y(v)); }
  g.textAlign = "center"; g.textBaseline = "top"; [0, .25, .5, .75, 1].forEach(function (x) { g.fillText(Math.round(x * 100) + "%", X(x), T + ph + 5); }); g.fillText("targets missed (reach miss)", L + pw / 2, T + ph + 19);
  g.save(); g.translate(11, T + ph / 2); g.rotate(-Math.PI / 2); g.textBaseline = "middle"; g.fillText("peak torque (N·m)", 0, 0); g.restore();
  A._pts = []; ds.forEach(function (d, i) {
    var x = X(d.F[0]), y = Y(d.F[1]), r = 7 + 9 * Math.sqrt(d.F[2] / (sg || 1)); A._pts.push([x, y, Math.max(r, 16)]);
    g.fillStyle = i === A.sel ? COL.botorch : "rgba(79,143,216,.55)"; g.strokeStyle = i === A.sel ? COL.ink : COL.botorch; g.lineWidth = i === A.sel ? 2.5 : 1; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.stroke();
    g.fillStyle = COL.ink; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(i + 1, x, y);
  });
}
$("a-front").addEventListener("pointerdown", function (e) {
  var r = this.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, best = -1, bd = 1e9;
  (A._pts || []).forEach(function (p, i) { var d = Math.hypot(p[0] - x, p[1] - y); if (d < bd) { bd = d; best = i; } }); if (best >= 0 && bd < 40) selectArm(best, true);
});
function drawArm() {
  var s = fit($("a-cv"), 0.72, 230), g = s.g, d = A.designs[A.sel], task = D.arms[A.task], tg = task.targets, sh = task.shoulder_h;
  var reach = d.base_x, i; d.lengths.forEach(function (v) { reach += v; });
  var xmin = -0.08, xmax = Math.max(reach, Math.max.apply(null, tg.map(function (t) { return t[0]; }))) + 0.08, zmax = Math.max(sh + reach - d.base_x, Math.max.apply(null, tg.map(function (t) { return t[1]; }))) + 0.06, zmin = -0.04;
  var sc = Math.min(s.w / (xmax - xmin), s.h / (zmax - zmin)), ox = (s.w - sc * (xmax - xmin)) / 2 - sc * xmin, oz = s.h - (s.h - sc * (zmax - zmin)) / 2 + sc * zmin;
  function PX(x) { return ox + x * sc; } function PZ(z) { return oz - z * sc; }
  g.fillStyle = "#eef1f5"; g.fillRect(0, PZ(0), s.w, s.h - PZ(0)); g.strokeStyle = "#b9c0cc"; g.lineWidth = 1.5; g.beginPath(); g.moveTo(0, PZ(0)); g.lineTo(s.w, PZ(0)); g.stroke();
  if (task.obstacle) { var o = task.obstacle; g.fillStyle = "rgba(192,57,43,.25)"; g.strokeStyle = COL.red; g.fillRect(PX(o.xmin), PZ(o.zmax), (o.xmax - o.xmin) * sc, (o.zmax - o.zmin) * sc); g.strokeRect(PX(o.xmin), PZ(o.zmax), (o.xmax - o.xmin) * sc, (o.zmax - o.zmin) * sc); g.fillStyle = COL.red; g.textAlign = "center"; g.fillText("obstacle", PX((o.xmin + o.xmax) / 2), PZ(o.zmax) - 6); }
  g.strokeStyle = "#8a93a3"; g.lineWidth = 6; g.beginPath(); g.moveTo(PX(d.base_x), PZ(0)); g.lineTo(PX(d.base_x), PZ(sh)); g.stroke();
  // timeline state
  var wps = waypoints(d), segs = wps.length - 1, hold = 0.5, tt = A.t, q, u = 0, seg = -1, now = 0;
  if (tt < hold) q = wps[0]; else { var tr = tt - hold; seg = Math.min(segs - 1, Math.floor(tr)); u = tt - hold >= segs ? 1 : tr - seg; var a = wps[seg], b = wps[seg + 1], s_ = minjerk(u); q = a.map(function (v, j) { return v + (b[j] - v) * s_; });
    var tq = d.seg_torque[seg], f = u * (tq.length - 1), j0 = Math.min(tq.length - 2, Math.floor(f)); now = lerp(tq[j0], tq[j0 + 1], f - j0); }
  if (tt >= hold + segs) { seg = segs - 1; u = 1; }
  var done = 0; A.hits = {}; for (i = 0; i < d.order.length; i++) if (seg > i || (seg === i && u >= 0.999)) A.hits[d.order[i]] = 1;
  tg.forEach(function (t, ti) {
    var ok = d.reached[ti], hit = A.hits[ti]; g.beginPath(); g.arc(PX(t[0]), PZ(t[1]), hit ? 6 : 4.5, 0, 7);
    g.fillStyle = !ok ? COL.red : hit ? COL.green : "#9db4d8"; g.fill(); g.strokeStyle = "#fff"; g.lineWidth = 1; g.stroke();
  });
  var P = fk(d, q); g.lineCap = "round"; g.lineJoin = "round";
  for (i = 0; i < d.lengths.length; i++) { g.strokeStyle = "rgba(0,0,0,.18)"; g.lineWidth = Math.max(5, d.widths[i] * sc * 0.9) + 3; g.beginPath(); g.moveTo(PX(P[i][0]), PZ(P[i][1])); g.lineTo(PX(P[i + 1][0]), PZ(P[i + 1][1])); g.stroke();
    g.strokeStyle = COL.botorch; g.lineWidth = Math.max(5, d.widths[i] * sc * 0.9); g.beginPath(); g.moveTo(PX(P[i][0]), PZ(P[i][1])); g.lineTo(PX(P[i + 1][0]), PZ(P[i + 1][1])); g.stroke(); }
  P.forEach(function (p, j) { g.fillStyle = "#fff"; g.strokeStyle = COL.ink; g.lineWidth = 1.5; g.beginPath(); g.arc(PX(p[0]), PZ(p[1]), j === P.length - 1 ? 3 : 5, 0, 7); g.fill(); g.stroke(); });
  var tip = P[P.length - 1]; g.fillStyle = "#f29b1d"; g.beginPath(); g.arc(PX(tip[0]), PZ(tip[1]), 7, 0, 7); g.fill(); g.strokeStyle = COL.ink; g.lineWidth = 1; g.stroke();
  g.fillStyle = "rgba(255,255,255,0.88)"; g.fillRect(2, 2, Math.max(g.measureText("green = reached · red = missed").width, g.measureText("orange = 1 kg payload").width) + 14, 36); g.fillStyle = COL.mute; g.textAlign = "left"; g.fillText("green = reached · red = missed", 8, 14); g.fillText("orange = 1 kg payload", 8, 30);
  var nh = Object.keys(A.hits).length; g.fillStyle = COL.ink; g.textAlign = "right"; g.fillText("visited " + nh + " / " + d.n_reached, s.w - 8, 14);
  $("s-now").textContent = now.toFixed(1); return segs + hold + 0.5;
}
function aDur() { var d = A.designs[A.sel]; return waypoints(d).length - 1 + 0.5 + 0.5; }
function aTick(ts) {
  if (!A.playing) return; if (!A.last) A.last = ts; A.t += (ts - A.last) / 1000 * (+$("a-speed").value); A.last = ts;
  if (A.t >= aDur()) { A.t = aDur(); drawArm(); A.playing = false; $("a-play").textContent = "Replay"; return; }
  drawArm(); requestAnimationFrame(aTick);
}
function aStart() { A.t = 0; A.last = 0; A.playing = true; $("a-play").textContent = "Stop"; requestAnimationFrame(aTick); }
$("a-play").onclick = function () { if (A.playing) { A.playing = false; this.textContent = "Replay"; } else aStart(); };
$("a-easy").onclick = function () { A.playing = false; loadArm("easy_mj"); };
$("a-medium").onclick = function () { A.playing = false; loadArm("medium_mj"); };
loadArm("easy_mj"); A.playing = false; A.t = 99; drawArm(); $("a-play").textContent = "Replay";

/* =============== 3. Is it worth it? =============== */
var C = { task: "easy_mj", lc: Math.log10(1) };
var CMETH = [["BoTorch q=1", "botorch", COL.botorch], ["BoTorch q=5", "botorch5", "#4f8fd8"], ["GP-BO", "gpbo", "#2b83ba"], ["SA-NSGA-II", "sansga", COL.sansga], ["tuned GA", "ga", COL.ga]];
var CSTAR_NOTE = { easy_mj: "BoTorch q=1 breaks even above about 1.1 s per simulation.", medium_mj: "BoTorch q=1 breaks even only above about 110 s per simulation (95% CI 45 s to never).", spatial: "BoTorch never reaches the GA's quality on this task (invalid designs); only SA-NSGA-II gets there, above about 2 s per simulation (wide CI)." };
function cRows(task) {
  var rows = D.crossover.filter(function (r) { return r.task === task && r.target === "200"; }), out = [];
  CMETH.forEach(function (m) {
    if (m[0] === "tuned GA") { var ga = rows[0]; out.push({ name: m[0], color: m[2], n: 200, ovh: ga.overhead_ga }); return; }
    var r = rows.filter(function (x) { return x.method === m[0]; })[0]; if (!r) return; out.push({ name: m[0], color: m[2], n: r.n, ovh: r.overhead, cstar: r.cstar });
  }); return out;
}
function fmtT(s) { if (s < 1) return (s * 1000).toFixed(s < .01 ? 1 : 0) + " ms"; if (s < 100) return s.toFixed(s < 10 ? 2 : 1) + " s"; if (s < 7200) return (s / 60).toFixed(s < 600 ? 1 : 0) + " min"; if (s < 172800) return (s / 3600).toFixed(1) + " h"; return (s / 86400).toFixed(1) + " days"; }
function renderCost() {
  var c = Math.pow(10, C.lc), rows = cRows(C.task); $("c-val").textContent = fmtT(c);
  rows.forEach(function (r) { r.t = r.n == null ? null : r.ovh + r.n * c; });
  var best = null; rows.forEach(function (r) { if (r.t != null && (best == null || r.t < best.t)) best = r; });
  var s = fit($("c-cv"), 0.62, 250), g = s.g, L = 96, Rr = 12, T = 8, B = 30, pw = s.w - L - Rr, bh = (s.h - T - B) / rows.length, lo = -2, hi = 6;
  function X(t) { return L + (Math.log10(Math.max(t, 1e-2)) - lo) / (hi - lo) * pw; }
  g.strokeStyle = COL.line; g.fillStyle = COL.mute; g.lineWidth = 1; g.textAlign = "center"; g.textBaseline = "top";
  [[-2, "10 ms"], [0, "1 s"], [2, "100 s"], [3.5, "1 h"], [4.94, "1 day"]].forEach(function (a) { var x = L + (a[0] - lo) / (hi - lo) * pw; g.beginPath(); g.moveTo(x, T); g.lineTo(x, T + bh * rows.length); g.stroke(); g.fillText(a[1], x, T + bh * rows.length + 6); });
  var ga = rows[rows.length - 1];
  rows.forEach(function (r, i) {
    var y = T + i * bh + bh * 0.16, h = bh * 0.68; g.textAlign = "right"; g.textBaseline = "middle"; g.fillStyle = COL.ink; g.fillText(r.name, L - 8, y + h / 2);
    if (r.t == null) { g.fillStyle = COL.red; g.textAlign = "left"; g.fillText("never reaches the GA's quality", L + 6, y + h / 2); return; }
    g.fillStyle = r === best ? r.color : r.color; g.globalAlpha = r === best ? 1 : .55; g.fillRect(L, y, X(r.t) - L, h); g.globalAlpha = 1;
    if (r === best) { g.strokeStyle = COL.ink; g.lineWidth = 2; g.strokeRect(L, y, X(r.t) - L, h); }
    g.fillStyle = r !== ga && r.t > ga.t * 1.0001 ? COL.red : COL.ink; g.textAlign = "left"; var lab = fmtT(r.t) + (r === best ? "  fastest" : ""); var tx = X(r.t) + 6; if (tx + g.measureText(lab).width > s.w - 4) { tx = X(r.t) - 6 - g.measureText(lab).width; g.fillStyle = "#fff"; } g.fillText(lab, tx, y + h / 2);
  });
  var bt = rows.filter(function (r) { return r.name === "BoTorch q=1"; })[0], txt;
  if (bt.t == null) txt = "At " + fmtT(c) + " per simulation BoTorch never reaches the GA's quality on this task. ";
  else txt = "At " + fmtT(c) + " per simulation BoTorch q=1 needs " + fmtT(bt.t) + " vs " + fmtT(ga.t) + " for the tuned GA (" + (bt.t < ga.t ? "BoTorch is " + (ga.t / bt.t).toFixed(1) + "× faster" : "the GA is " + (bt.t / ga.t).toFixed(1) + "× faster") + "). Fastest: " + best.name + ". ";
  $("c-take").textContent = txt + CSTAR_NOTE[C.task];
}
$("c-task").onchange = function () { C.task = this.value; renderCost(); };
$("c-slider").oninput = function () { C.lc = -3 + this.value / 1000 * 6; renderCost(); };
C.lc = -3 + 333 / 1000 * 6; renderCost();

/* =============== 4. Which method? =============== */
var QS = [
  { id: "noisy", q: "Is the objective noisy (the same design gives different scores)?", o: [["no", "No, deterministic"], ["yes", "Yes, noisy"]] },
  { id: "vars", q: "How many design variables?", o: [["few", "About 5"], ["mid", "About 10–15"], ["many", "20 or more"]] },
  { id: "struct", q: "Does the design change structure (e.g. number of links) or do many designs fail outright?", o: [["no", "No"], ["yes", "Yes"]] },
  { id: "slow", q: "How long does one simulation take?", o: [["fast", "Under 1 s"], ["mid", "1 s to 1 min"], ["slow", "Over 1 min"]] }
];
var ANS = {};
function recommend(a) {
  if (a.noisy === "yes") return { w: 1, h: "Use SA-NSGA-II or a tuned GA, and re-score the final designs with more noise samples.", y: "On our noisy gripper task, with noise-free re-scoring, no BoTorch comparison outperformed the tuned GA at any budget, and only SA-NSGA-II was better (at 50 simulations). Noise rewards lucky evaluations, so the model-based advantage seen in the noisy score was partly winner's curse." };
  if (a.struct === "yes" && a.vars === "many") return { w: 1, h: "Use SA-NSGA-II or a tuned GA. If you want BO, model feasibility separately.", y: "On our 22-variable spatial task about 7% of designs are invalid. Plain BoTorch ends worse than the tuned GA (gap 0.230 vs 0.170, Holm p = 0.01); BoTorch plus a feasibility model outperformed the GA in 8 of 10 seeds (0.123, p = 0.027)." };
  if (a.struct === "yes") return { h: a.slow === "slow" ? "BoTorch q=1 can break even, but verify first." : "Use SA-NSGA-II.", y: a.slow === "slow" ? "On our medium task (variable links, obstacle) BoTorch only breaks even above about 110 s per simulation (CI 45 s to never), and its HV gap (0.118 vs 0.124) is not significantly better than the GA." : "On our medium task the model-based methods were 0.03 ahead at 50–100 simulations, not significant, and BoTorch costs about 2000 s of overhead per 200 simulations. SA-NSGA-II gets the same quality at almost no overhead." };
  if (a.vars === "few") { if (a.slow === "fast") return { h: "Use SA-NSGA-II, unless the simulation count (not time) is your limit; then BoTorch q=1.", y: "On our easy task BoTorch outperforms the GA in 10 of 10 seeds at every budget, but its overhead (about 146 s per 200 simulations) only breaks even above about 1.1 s per simulation. SA-NSGA-II also outperforms the GA in 10 of 10 seeds and breaks even at about 18 ms per simulation." }; return { h: "Use BoTorch q=1.", y: "Few variables, fixed structure and costly simulations is where it is beneficial: it matches the GA's 200-simulation quality after about 63 simulations, and outperforms the GA at every budget (10 of 10 seeds, Holm p = 0.01)." }; }
  if (a.slow === "slow") return { h: "BoTorch q=1 is reasonable; compare against SA-NSGA-II.", y: "With about 10–15 variables and very costly simulations the saved simulations outweigh the overhead (medium-task break-even about 110 s), but the advantage over a tuned GA was not significant in our data." };
  return { h: "Use SA-NSGA-II or a tuned GA.", y: "With many variables and cheap simulations the overhead of a Gaussian-process model is not repaid; in our data the evolutionary baselines are as good or better." };
}
function renderPick() {
  var box = $("p-q"); box.innerHTML = ""; var i, nextIdx = -1;
  for (i = 0; i < QS.length; i++) { var q = QS[i]; if (ANS[q.id] == null && nextIdx < 0) nextIdx = i; }
  QS.forEach(function (q, idx) {
    if (nextIdx >= 0 && idx > nextIdx) return;
    var d = document.createElement("div"); d.className = "q"; d.innerHTML = "<h3>" + (idx + 1) + ". " + q.q + "</h3>"; var o = document.createElement("div"); o.className = "opts";
    q.o.forEach(function (op) { var b = document.createElement("button"); b.className = "chip"; b.textContent = op[1]; b.setAttribute("aria-pressed", ANS[q.id] === op[0]); b.onclick = function () { ANS[q.id] = op[0]; var later = false; QS.forEach(function (z) { if (later && z.id !== q.id) { } }); renderPick(); }; o.appendChild(b); });
    d.appendChild(o); box.appendChild(d);
  });
  var rec = $("p-rec"); rec.innerHTML = "";
  if (nextIdx < 0) { var r = recommend(ANS); var e = document.createElement("div"); e.className = "rec" + (r.w ? " warn" : ""); e.innerHTML = "<h3>" + r.h + "</h3><div>Why: " + r.y + "</div><div class=\"small\" style=\"margin-top:6px\">Rule of thumb from four tasks and 10 seeds each, not a guarantee.</div>"; rec.appendChild(e); }
}
$("p-reset").onclick = function () { ANS = {}; renderPick(); };
renderPick();

/* =============== 5. AI agents (exploratory) =============== */
function renderAI() {
  var s = fit($("l-cv"), 0.66, 260), g = s.g, L = s.w < 520 ? 156 : 168, Rr = 14, T = 12, B = 34, pw = s.w - L - Rr, ph = s.h - T - B, lo = 0.55, hi = 1.0, runs = D.llm.runs, rnd = D.llm.random;
  function X(v) { return L + (v - lo) / (hi - lo) * pw; }
  g.fillStyle = "rgba(120,120,120,.18)"; g.fillRect(X(rnd.mean - rnd.ci95), T, X(rnd.mean + rnd.ci95) - X(rnd.mean - rnd.ci95), ph); g.strokeStyle = COL.ga; g.lineWidth = 1.5; g.beginPath(); g.moveTo(X(rnd.mean), T); g.lineTo(X(rnd.mean), T + ph); g.stroke();
  g.fillStyle = COL.ga; g.textAlign = "right"; g.textBaseline = "top"; g.fillText("random", X(rnd.mean) - 4, T + 1); g.textAlign = "left";
  g.strokeStyle = COL.line; g.fillStyle = COL.mute; g.textAlign = "center"; [0.6, 0.7, 0.8, 0.9, 1.0].forEach(function (v) { g.beginPath(); g.moveTo(X(v), T); g.lineTo(X(v), T + ph); g.stroke(); g.fillText(v.toFixed(1), X(v), T + ph + 5); });
  g.fillText("hypervolume of 20 designs (higher = better)", L + pw / 2 - 20, T + ph + 19);
  var agents = ["claude", "gpt", "gemini"], names = { claude: "Opus 5.5", gpt: "Astra 6.2", gemini: "Hydrogen 4" }, rows = [], rh = ph / 6;
  agents.forEach(function (a) { ["named", "obfuscated"].forEach(function (p) { rows.push([a, p]); }); });
  rows.forEach(function (r, i) {
    var y = T + i * rh + rh / 2; g.fillStyle = COL.ink; g.textAlign = "right"; g.textBaseline = "middle"; g.fillText(names[r[0]] + (r[1] === "named" ? " (physics)" : " (no physics)"), L - 8, y - 7);
    g.strokeStyle = "#eef0f4"; g.beginPath(); g.moveTo(L, T + (i + 1) * rh); g.lineTo(L + pw, T + (i + 1) * rh); g.stroke();
    var rr = runs.filter(function (x) { return x.agent === r[0] && x.physics === r[1]; }), m = 0;
    rr.forEach(function (x, j) { m += x.hv / rr.length; var good = x.hv > rnd.mean + rnd.ci95; g.fillStyle = good ? COL.botorch : COL.red; g.globalAlpha = .9; g.beginPath(); g.arc(X(x.hv), y + (j - 1) * 6, 5, 0, 7); g.fill(); g.globalAlpha = 1; });
    g.fillStyle = COL.mute; g.textAlign = "right"; g.fillText("mean " + m.toFixed(2), L - 8, y + 9);
  });
}
$("l-take").textContent = "Exploratory (3 runs per cell, off-the-shelf AI agents): with the physics named in the prompt, Gemini Hydrogen 4 (0.92) and Claude Opus 5.5 (0.85) start above random designs (0.66), Astra 6.2 does not (0.68). Without physics all three are near the random or random-start level (0.67–0.72). The AI agents help most as a knowledgeable first guess, not as a replacement for the simulator.";
renderAI();


/* =============== 6. 3-D viewer: lazy loaded (three.js r128 from cdn.jsdelivr.net, then data, then the viewer) =============== */
(function () {
  var host = $("view3d"), started = false;
  window.v3Fallback = function (msg) { $("v3-ui").style.display = "none"; $("v3-loading").style.display = "none"; $("v3-fallback").style.display = "block"; $("v3-msg").textContent = msg || "3D view needs WebGL; here is a video of the same arm."; };
  function webgl() { try { var c = document.createElement("canvas"); return !!(window.WebGLRenderingContext && (c.getContext("webgl") || c.getContext("experimental-webgl"))); } catch (e) { return false; } }
  function load(srcs, done) { var i = 0; (function next() { if (i >= srcs.length) return done(); var s = document.createElement("script"); s.src = srcs[i++]; s.onload = next; s.onerror = function () { window.v3Fallback("3D view needs WebGL and the three.js library (could not load); here is a video of the same arm."); }; document.head.appendChild(s); })(); }
  function start() {
    if (started) return; started = true;
    if (!webgl()) return window.v3Fallback(); $("v3-ui").style.display = "block";
    load(["https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js", "https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js", "viewer3d_data.js", "viewer3d.js"], function () { $("v3-loading").style.display = "none"; });
  }
  if ("IntersectionObserver" in window) { var io = new IntersectionObserver(function (e) { if (e[0].isIntersecting) { io.disconnect(); start(); } }, { rootMargin: "300px" }); io.observe(host); } else start();
})();

/* =============== 5b. Did feedback help? + designs before/after feedback (exploratory; MuJoCo, easy task; saved designs re-scored with the unmodified evaluator) =============== */
var AG = { key: "claude", cond: "removed" };
(function () {
  if (typeof FEEDBACK === "undefined" || typeof AGENTS === "undefined") return;
  var order = ["claude", "gpt", "gemini"], names = { claude: "Opus 5.5", gpt: "Astra 6.2", gemini: "Hydrogen 4" }, full = { claude: "Claude Opus 5.5", gpt: "Astra 6.2", gemini: "Gemini Hydrogen 4" }, CN = { removed: "physics removed", named: "physics named" };
  function build(id, items, key, cb) { var el = $(id); items.forEach(function (it) { var b = document.createElement("button"); b.className = "chip"; b.id = id + "-" + it[0]; b.textContent = it[1]; b.onclick = function () { cb(it[0]); }; el.appendChild(b); }); }
  build("fb-cond", [["removed", "Physics removed"], ["named", "Physics named"]], "cond", function (k) { AG.cond = k; drawAll(); });
  build("ag-tabs", order.map(function (k) { return [k, names[k]]; }), "key", function (k) { AG.key = k; drawAll(); });
  var allT = [], allS = []; ["named", "removed"].forEach(function (c) { order.forEach(function (k) { FEEDBACK.conditions[c][k].designs.forEach(function (d) { allT.push(d.torque); allS.push(d.sag); }); }); });
  AGENTS.ga.front.forEach(function (f) { allT.push(f[1]); allS.push(f[2]); });
  var yMax = Math.ceil(Math.max.apply(null, allT) / 5) * 5, sLo = Math.log10(Math.min.apply(null, allS)), sHi = Math.log10(Math.max.apply(null, allS)), xMax = 1;
  function envelope() { var f = AGENTS.ga.front.map(function (p) { return [p[0], p[1]]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }), out = [], best = Infinity; f.forEach(function (p) { if (p[1] < best) { out.push(p); best = p[1]; } }); return out; }
  var ENV = envelope();
  function sgn(v) { return (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(3); }

  function drawSlope() {   // per agent: 3 runs, HV(round 1 + 20 random) -> HV(round 1 + round 2); blue if gain > 0, red if not
    var C = FEEDBACK.conditions[AG.cond], s = fit($("fb-cv"), 0.42, 250), g = s.g, L = 52, Rr = 8, T = 22, B = 48, ph = s.h - T - B, pw = (s.w - L - Rr) / 3, lo = 0.6, hi = 1.0;
    function Y(v) { return T + ph - (v - lo) / (hi - lo) * ph; }
    g.strokeStyle = COL.line; g.fillStyle = COL.mute; g.lineWidth = 1; g.textAlign = "right"; g.textBaseline = "middle";
    for (var v = lo; v <= hi + 1e-9; v += 0.1) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(s.w - Rr, Y(v)); g.stroke(); g.fillText(v.toFixed(1), L - 6, Y(v)); }
    g.save(); g.translate(10, T + ph / 2); g.rotate(-Math.PI / 2); g.textAlign = "center"; g.textBaseline = "top"; g.fillText("hypervolume", 0, -6); g.restore();
    order.forEach(function (k, j) {
      var a = C[k], x0 = L + j * pw + pw * 0.28, x1 = L + j * pw + pw * 0.72;
      g.fillStyle = COL.ink; g.textAlign = "center"; g.textBaseline = "bottom"; g.font = "600 13px system-ui, sans-serif"; g.fillText(names[k], L + j * pw + pw / 2, T - 6); g.font = "";
      g.fillStyle = COL.mute; g.textBaseline = "top"; var nar = pw < 150; g.fillText(nar ? "+random" : "r1 + 20 random", x0, T + ph + 5); g.fillText(nar ? "+r2" : "r1 + r2", x1, T + ph + 5);
      a.runs.forEach(function (r) { var c = r.gain > 0 ? COL.feas : COL.red; g.strokeStyle = c; g.fillStyle = c; g.lineWidth = 2; g.beginPath(); g.moveTo(x0, Y(r.hv_ctrl)); g.lineTo(x1, Y(r.hv_r12)); g.stroke();
        [[x0, r.hv_ctrl], [x1, r.hv_r12]].forEach(function (p) { g.beginPath(); g.arc(p[0], Y(p[1]), 4, 0, 7); g.fill(); }); });
      var c = a.gain_mean > 0 ? COL.feas : COL.red; g.fillStyle = c; g.textAlign = "center"; g.textBaseline = "top"; g.font = "600 13px system-ui, sans-serif"; g.fillText((nar ? "gain " : "mean gain ") + sgn(a.gain_mean), L + j * pw + pw / 2, T + ph + 26); g.font = "";
    });
    $("fb-cap").innerHTML = "Each line is one run (3 per agent, " + CN[AG.cond] + "): left = hypervolume of round 1 plus 20 random designs (mean of 30 draws), right = round 1 plus the agent's own round 2. <b>Gain = right − left.</b> Blue: gain above 0; red: not. Easy task, MuJoCo evaluator. Exploratory: 3 runs per condition, settings not controlled.";
  }
  function drawScatter() {
    var C = FEEDBACK.conditions[AG.cond][AG.key], s = fit($("ag-cv"), 0.62, 280), g = s.g, L = 46, Rr = 14, T = 14, B = 40, pw = s.w - L - Rr, ph = s.h - T - B;
    function X(v) { return L + v / xMax * pw; } function Y(v) { return T + ph - Math.min(v, yMax) / yMax * ph; }
    g.strokeStyle = COL.line; g.fillStyle = COL.mute; g.lineWidth = 1; g.textAlign = "right"; g.textBaseline = "middle";
    for (var v = 0; v <= yMax; v += 5) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(L + pw, Y(v)); g.stroke(); g.fillText(v, L - 6, Y(v)); }
    g.textAlign = "center"; g.textBaseline = "top"; for (v = 0; v <= xMax + 1e-9; v += 0.2) { g.beginPath(); g.moveTo(X(v), T); g.lineTo(X(v), T + ph); g.stroke(); g.fillText(v.toFixed(1), X(v), T + ph + 5); }
    g.fillStyle = COL.mute; g.fillText(pw < 400 ? "reach miss (lower is better)" : "reach miss (fraction of 30 targets not reached; lower is better)", L + pw / 2, T + ph + 22);
    g.save(); g.translate(12, T + ph / 2); g.rotate(-Math.PI / 2); g.textAlign = "center"; g.textBaseline = "top"; g.fillText("peak torque (N·m)", 0, -6); g.restore();
    g.strokeStyle = COL.ga; g.lineWidth = 2; g.globalAlpha = .9; g.beginPath(); ENV.forEach(function (p, i) { if (i === 0) g.moveTo(X(p[0]), Y(p[1])); else { g.lineTo(X(p[0]), Y(ENV[i - 1][1])); g.lineTo(X(p[0]), Y(p[1])); } }); g.lineTo(X(xMax), Y(ENV[ENV.length - 1][1])); g.stroke(); g.globalAlpha = 1;
    g.fillStyle = COL.ga; g.textAlign = "right"; g.textBaseline = "bottom"; g.fillText("tuned GA, 200 sims", X(xMax) - 4, Y(ENV[ENV.length - 1][1]) - 4);
    C.designs.forEach(function (d) {       // circle = round 1, triangle = round 2; fill = tip deflection (log); dark outline = non-dominated within round 1 + 2
      var t = (Math.log10(d.sag) - sLo) / (sHi - sLo), x = X(d.miss), y = Y(d.torque), r = d.nd ? 6.5 : 5; g.beginPath();
      if (d.round === 1) g.arc(x, y, r, 0, 7); else { g.moveTo(x, y - r - 1); g.lineTo(x + r + 1, y + r); g.lineTo(x - r - 1, y + r); g.closePath(); }
      g.fillStyle = sagColor(t); g.globalAlpha = d.nd ? 1 : .6; g.fill(); g.globalAlpha = 1; g.strokeStyle = d.nd ? COL.botorch : "rgba(0,0,0,.3)"; g.lineWidth = d.nd ? 2 : .8; g.stroke();
    });
    g.fillStyle = COL.mute; g.textAlign = "left"; g.textBaseline = "top"; g.fillText("deflection:", L + 6, T + 4); for (var i = 0; i < 40; i++) { g.fillStyle = sagColor(i / 39); g.fillRect(L + 68 + i * 2, T + 3, 2, 10); }
    g.fillStyle = COL.mute; if (pw < 400) { g.fillText("low → high (log)", L + 154, T + 4); g.fillText("● round 1   ▲ round 2   outline = non-dom.", L + 6, T + 20); } else g.fillText("low → high (log)    ● round 1   ▲ round 2   blue outline = non-dominated", L + 154, T + 4);
    var n1 = C.designs.filter(function (d) { return d.round === 1; }), n2 = C.designs.filter(function (d) { return d.round === 2; }), nd2 = n2.filter(function (d) { return d.nd; }).length, nd1 = n1.filter(function (d) { return d.nd; }).length, r = C.runs.filter(function (q) { return q.rep === C.median_rep; })[0];
    $("ag-cap").innerHTML = "<b>" + full[AG.key] + ", " + CN[AG.cond] + "</b>: run " + C.median_rep + " of 3 (median round-1 hypervolume). Non-dominated in the 40 designs: " + nd1 + " from round 1, " + nd2 + " from round 2. Hypervolume: round 1 <b>" + r.hv_r1.toFixed(3) + "</b>; round 1 + 20 random <b>" + r.hv_ctrl.toFixed(3) + "</b>; round 1 + round 2 <b>" + r.hv_r12.toFixed(3) + "</b>. The tuned GA reaches " + AGENTS.ga.hv.toFixed(3) + " after 200 simulations (" + AGENTS.ga.hv_20.toFixed(3) + " after its first 20): the agents used 20 or 40, so this is not a matched-budget comparison. Exploratory.";
  }
  function drawNote() {
    var C = FEEDBACK.conditions[AG.cond], t = "";
    if (AG.cond === "removed") t = "Physics removed: round 2 shows each agent its own simulated scores. Only Gemini Hydrogen 4 improved (+" + C.gemini.gain_mean.toFixed(3) + ", 3 of 3 runs), by fitting the scores as a function; Claude Opus 5.5 spent points on one-variable probes (" + sgn(C.claude.gain_mean) + ") and Astra 6.2 mostly stayed near its round-1 designs (" + sgn(C.gpt.gain_mean) + "; 63% of its round-2 points lie within 0.05 of a round-1 point).";
    else t = "Physics named: round 2 shows each agent its own simulated scores. Gemini Hydrogen 4 (" + sgn(C.gemini.gain_mean) + ") and Claude Opus 5.5 (" + sgn(C.claude.gain_mean) + ") gain in 3 of 3 runs (Claude's mean is dominated by one run); Astra 6.2 does not (" + sgn(C.gpt.gain_mean) + "). The explanation in the paper (Gemini fits the scores, Claude probes one variable at a time, Astra stays near round 1) was read from the physics-removed replies.";
    $("fb-note").textContent = t;
  }
  function drawAll() {
    ["removed", "named"].forEach(function (k) { $("fb-cond-" + k).setAttribute("aria-pressed", k === AG.cond); }); order.forEach(function (k) { $("ag-tabs-" + k).setAttribute("aria-pressed", k === AG.key); });
    drawSlope(); drawScatter(); drawNote();
  }
  AG.draw = drawAll; drawAll();
})();

window.addEventListener("resize", function () { renderWatch(); drawFront(); drawArm(); renderCost(); renderAI(); if (AG.draw) AG.draw(); });
})();
