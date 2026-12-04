/* Section 6: 3-D replay of MuJoCo states (three.js r128). Loaded lazily: demo.js injects three.js, OrbitControls, viewer3d_data.js and then this file. */
(function () {
"use strict";
var D = window.VIEW3D, T = window.THREE;
function $(id) { return document.getElementById(id); }
var TASKS = ["easy", "medium", "spatial"], NAMES = { easy: "easy", medium: "medium (obstacle)", spatial: "spatial (3-D)" };
var CAM = { easy: { pos: [0.95, -1.35, 0.85], tgt: [0.36, 0, 0.45] }, medium: { pos: [1.0, -1.45, 0.85], tgt: [0.38, 0, 0.45] }, spatial: { pos: [1.7, -1.5, 1.15], tgt: [0.5, 0, 0.3] } };
var host = $("v3-host"), canvasWrap = $("v3-wrap");
var renderer, scene, camera, controls, state = { task: "easy", di: 0, f: 0, playing: false, last: 0, speed: 1, group: null, dirty: true, visible: true, tpos: [], dyn: [], mot: [], pay: null, tmesh: [] };

function init() {
  renderer = new T.WebGLRenderer({ antialias: true, alpha: false });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
  renderer.setClearColor(0xf3f5f8, 1); canvasWrap.appendChild(renderer.domElement); renderer.domElement.className = "touch"; renderer.domElement.style.touchAction = "none";
  scene = new T.Scene(); camera = new T.PerspectiveCamera(40, 1, 0.05, 20); camera.up.set(0, 0, 1);
  scene.add(new T.HemisphereLight(0xffffff, 0xb9c0cc, 0.75));
  var sun = new T.DirectionalLight(0xffffff, 0.8); sun.position.set(1.2, -1.0, 2.4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  var sc = sun.shadow.camera; sc.left = -1.6; sc.right = 1.6; sc.top = 1.6; sc.bottom = -1.6; sc.near = 0.5; sc.far = 6; sun.shadow.bias = -0.0006; scene.add(sun); scene.add(sun.target); sun.target.position.set(0.5, 0, 0);
  controls = new T.OrbitControls(camera, renderer.domElement); controls.enableDamping = true; controls.dampingFactor = 0.12; controls.minDistance = 0.4; controls.maxDistance = 5; controls.maxPolarAngle = Math.PI * 0.52;
  controls.addEventListener("change", function () { state.dirty = true; });
  window.addEventListener("resize", resize); resize();
  buildTabs(); setTask("easy"); requestAnimationFrame(loop);
}
function resize() {
  var w = canvasWrap.clientWidth || 320, h = Math.max(300, Math.min(560, Math.round(w * (w < 600 ? 1.0 : 0.62))));
  renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); state.dirty = true;
}
function buildTabs() {
  var t = $("v3-tabs"); t.innerHTML = "";
  TASKS.forEach(function (k) { var b = document.createElement("button"); b.className = "chip"; b.textContent = NAMES[k]; b.id = "v3-tab-" + k; b.onclick = function () { setTask(k); }; t.appendChild(b); });
}
function clearGroup() {
  if (!state.group) return; scene.remove(state.group);
  state.group.traverse(function (o) { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); state.group = null;
}
function setTask(k) {
  state.task = k; TASKS.forEach(function (x) { $("v3-tab-" + x).setAttribute("aria-pressed", x === k); });
  var b = $("v3-designs"); b.innerHTML = "";
  D.tasks[k].forEach(function (d, i) { var c = document.createElement("button"); c.className = "chip"; c.id = "v3-d" + i; c.style.fontSize = "13px"; c.textContent = d.label; c.onclick = function () { setDesign(i); }; b.appendChild(c); });
  setDesign(0); resetView();
}
function mat(color, opts) { return new T.MeshStandardMaterial(Object.assign({ color: color, metalness: 0.1, roughness: 0.7 }, opts || {})); }
function geomMesh(g) {
  var s = g.size, geo, m;
  if (g.type === "plane") { geo = new T.PlaneGeometry(2 * s[0], 2 * s[1]); m = mat(0xc9cfd8, { roughness: 0.95 }); }
  else if (g.type === "box") { geo = new T.BoxGeometry(2 * s[0], 2 * s[1], 2 * s[2]); }
  else if (g.type === "cylinder") { geo = new T.CylinderGeometry(s[0], s[0], 2 * s[1], 24); geo.rotateX(Math.PI / 2); }
  else if (g.type === "capsule") { geo = new T.CylinderGeometry(s[0], s[0], 2 * s[1], 16); geo.rotateX(Math.PI / 2); }
  else if (g.type === "sphere") { geo = new T.SphereGeometry(s[0], 20, 14); }
  else { geo = new T.BoxGeometry(2 * Math.max(s[0], .01), 2 * Math.max(s[1], .01), 2 * Math.max(s[2], .01)); }       // mesh -> bounding box approximation
  var n = g.name;
  if (!m) {
    if (n.indexOf("obs") === 0 || n === "obstacle") m = mat(0xc0392b, { transparent: true, opacity: 0.35, roughness: 0.6, depthWrite: false });
    else if (n === "pedestal") m = mat(0x4a505a, { metalness: 0.3, roughness: 0.5 });
    else m = mat(0xaab3c0, { metalness: 0.2, roughness: 0.45 });                                     // links: grey metal
  }
  var mesh = new T.Mesh(geo, m); mesh.castShadow = g.type !== "plane" && !(m.transparent); mesh.receiveShadow = true; mesh.matrixAutoUpdate = true; return mesh;
}
function setDesign(i) {
  state.di = i; var d = D.tasks[state.task][i]; clearGroup(); state.group = new T.Group(); scene.add(state.group);
  state.dyn = []; state.mot = []; state.tmesh = [];
  d.geoms.forEach(function (g) {
    var mesh = geomMesh(g); state.group.add(mesh);
    if (g.static) { mesh.position.set(g.pos[0], g.pos[1], g.pos[2]); mesh.quaternion.set(g.quat[1], g.quat[2], g.quat[3], g.quat[0]); }
    else state.dyn.push({ mesh: mesh, p: g.p, q: g.q });
    if (g.type === "plane") mesh.position.z -= 0.0005;
  });
  d.motors.forEach(function (arr) { var m = new T.Mesh(new T.SphereGeometry(0.03, 18, 12), mat(0x2a2e35, { metalness: 0.5, roughness: 0.4 })); m.castShadow = true; state.group.add(m); state.mot.push({ mesh: m, p: arr }); });
  var pay = new T.Mesh(new T.SphereGeometry(0.032, 20, 14), mat(0xf29b1d, { roughness: 0.4, emissive: 0x6b3b00, emissiveIntensity: 0.25 })); pay.castShadow = true; state.group.add(pay); state.pay = { mesh: pay, p: d.payload };
  d.targets.forEach(function (t, ti) {
    var m = new T.Mesh(new T.SphereGeometry(0.014, 14, 10), new T.MeshStandardMaterial({ color: t.reached ? 0x1e8e4e : 0xc0392b, roughness: 0.4, emissive: t.reached ? 0x0b4a26 : 0x6d1a12, emissiveIntensity: 0.5 }));
    m.position.set(t.p[0], t.p[1], t.p[2]); state.group.add(m); state.tmesh.push(m);
  });
  for (var j = 0; j < 3; j++) { var b = $("v3-d" + j); if (b) b.setAttribute("aria-pressed", j === i); }
  $("v3-scrub").max = d.nf - 1; state.f = 0; state.playing = false; $("v3-play").textContent = "Play"; apply(0);
}
var q1 = null, q2 = null;
function apply(f) {
  var d = D.tasks[state.task][state.di], i0 = Math.max(0, Math.min(d.nf - 1, Math.floor(f))), i1 = Math.min(d.nf - 1, i0 + 1), a = f - i0; q1 = q1 || new T.Quaternion(); q2 = q2 || new T.Quaternion();
  state.dyn.forEach(function (o) {
    var p = o.p, q = o.q; o.mesh.position.set(p[3 * i0] + (p[3 * i1] - p[3 * i0]) * a, p[3 * i0 + 1] + (p[3 * i1 + 1] - p[3 * i0 + 1]) * a, p[3 * i0 + 2] + (p[3 * i1 + 2] - p[3 * i0 + 2]) * a);
    q1.set(q[4 * i0 + 1], q[4 * i0 + 2], q[4 * i0 + 3], q[4 * i0]); q2.set(q[4 * i1 + 1], q[4 * i1 + 2], q[4 * i1 + 3], q[4 * i1]); o.mesh.quaternion.copy(q1).slerp(q2, a);
  });
  state.mot.forEach(function (o) { var p = o.p; o.mesh.position.set(p[3 * i0] + (p[3 * i1] - p[3 * i0]) * a, p[3 * i0 + 1] + (p[3 * i1 + 1] - p[3 * i0 + 1]) * a, p[3 * i0 + 2] + (p[3 * i1 + 2] - p[3 * i0 + 2]) * a); });
  var pp = state.pay.p; state.pay.mesh.position.set(pp[3 * i0] + (pp[3 * i1] - pp[3 * i0]) * a, pp[3 * i0 + 1] + (pp[3 * i1 + 1] - pp[3 * i0 + 1]) * a, pp[3 * i0 + 2] + (pp[3 * i1 + 2] - pp[3 * i0 + 2]) * a);
  // current target: the transition we are in (frame -> segment index -> target)
  var seg = Math.min(d.order.length, Math.floor((Math.max(0, f - 1e-6)) / D.frames_per_transition)), cur = seg < d.order.length ? d.order[seg] : null, visited = 0;
  d.targets.forEach(function (t, ti) { var done = t.reached && t.frame != null && f >= t.frame - 1e-6; if (done) visited++; var s = (ti === cur ? 1.9 : done ? 1.35 : 1); state.tmesh[ti].scale.set(s, s, s); });
  $("v3-name").textContent = d.label; $("v3-src").textContent = "Design: " + d.source + ".";
  $("v3-reached").textContent = d.n_reached + "/" + d.n_targets;
  $("v3-torque").textContent = d.F[1].toFixed(1) + " N·m";
  $("v3-sag").textContent = d.F[2].toFixed(1) + " mm";
  $("v3-cur").textContent = f < 1e-6 ? "home" : cur == null ? "back home" : "target " + (cur + 1) + " (visit " + (seg + 1) + " of " + d.order.length + ")";
  $("v3-scrub").value = Math.round(f); state.dirty = true;
}
function resetView() { var c = CAM[state.task]; camera.position.set(c.pos[0], c.pos[1], c.pos[2]); controls.target.set(c.tgt[0], c.tgt[1], c.tgt[2]); controls.update(); state.dirty = true; }
function loop(ts) {
  requestAnimationFrame(loop); if (!state.visible) { state.last = 0; return; }
  var d = D.tasks[state.task][state.di];
  if (state.playing) {
    if (!state.last) state.last = ts; var dt = (ts - state.last) / 1000; state.last = ts; state.f += dt * D.fps * state.speed;
    if (state.f >= d.nf - 1) { state.f = d.nf - 1; state.playing = false; $("v3-play").textContent = "Replay"; }
    apply(state.f);
  } else state.last = 0;
  controls.update(); if (state.dirty) { renderer.render(scene, camera); state.dirty = false; }
}
$("v3-play").onclick = function () { if (state.playing) { state.playing = false; this.textContent = "Play"; } else { var d = D.tasks[state.task][state.di]; if (state.f >= d.nf - 1) state.f = 0; state.playing = true; this.textContent = "Pause"; } };
$("v3-reset").onclick = resetView;
$("v3-speed").onchange = function () { state.speed = +this.value; };
$("v3-scrub").oninput = function () { state.playing = false; $("v3-play").textContent = "Play"; state.f = +this.value; apply(state.f); };
if ("IntersectionObserver" in window) new IntersectionObserver(function (e) { state.visible = e[0].isIntersecting; if (state.visible) state.dirty = true; }, { rootMargin: "100px" }).observe(host);
try { init(); window.__v3ready = true; } catch (e) { window.__v3error = String(e); if (window.v3Fallback) window.v3Fallback("3D view could not start (" + e.message + ")"); }
})();
