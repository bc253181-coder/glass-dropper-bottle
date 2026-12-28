// 150 帧转一圈。先疏后密地加载，拖动时画最近一张已加载的帧。
const N = 150, spin = document.getElementById('spin'), cv = document.getElementById('view'),
  cx = cv.getContext('2d'), btn = document.getElementById('play'), img = Array(N);
let pos = 0, drawn = -1, drag = null, v = 0, last = 0, ready = 0, failed = 0,
  auto = !matchMedia('(prefers-reduced-motion: reduce)').matches;

function nearest(i) {
  for (let d = 0; d < N; d++) for (const k of [(i + d) % N, (i - d + N) % N]) if (img[k]) return k;
  return -1;
}
function draw() {
  const i = nearest(((Math.round(pos) % N) + N) % N);
  if (i < 0 || i === drawn) return;
  drawn = i;
  cx.drawImage(img[i], 0, 0, cv.width, cv.height);
}
function announce() {
  const deg = Math.round((((pos % N) + N) % N) / N * 360) % 360;
  spin.setAttribute('aria-valuenow', deg);
  spin.setAttribute('aria-valuetext', deg < 20 || deg > 340 ? '正面' : deg > 160 && deg < 200 ? '背面' : deg + ' 度');
}
function setAuto(on) { auto = on; btn.textContent = on ? '暂停旋转' : '自动旋转'; }

const order = [...new Set([0, ...[16, 8, 4, 2, 1].flatMap(s => Array.from({ length: Math.ceil(N / s) }, (_, i) => i * s))])];
function load() {
  const i = order.shift();
  if (i === undefined) return;
  const im = new Image();
  im.onload = () => { img[i] = im; ready++; drawn = -1; draw(); load(); };
  im.onerror = () => { failed++; load(); };
  im.src = `frames/${String(i).padStart(3, '0')}.webp`;
}
for (let k = 0; k < 6; k++) load();

function tick(t) {
  const dt = Math.min(50, t - last); last = t;
  if (!drag) {
    if (auto && ready + failed === N) pos += dt * N / 9000;       // 自动时 9 秒一圈
    else if (Math.abs(v) > .002) { pos += v * dt; v *= Math.pow(.995, dt); announce(); }
  }
  draw();
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);

spin.addEventListener('pointerdown', e => { if (e.button) return; drag = { x: e.clientX, t: e.timeStamp }; v = 0; setAuto(false); spin.setPointerCapture(e.pointerId); });
spin.addEventListener('pointermove', e => {
  if (!drag) return;
  const d = (e.clientX - drag.x) / spin.clientWidth * N, dt = Math.max(1, e.timeStamp - drag.t);
  pos += d; v = .6 * v + .4 * d / dt; drag = { x: e.clientX, t: e.timeStamp }; announce();
});
const end = e => { if (drag && e.timeStamp - drag.t > 80) v = 0; drag = null; };
spin.addEventListener('pointerup', end); spin.addEventListener('pointercancel', end);
spin.addEventListener('keydown', e => {
  const k = { ArrowRight: 5, ArrowUp: 5, ArrowLeft: -5, ArrowDown: -5 }[e.key];
  if (k === undefined && e.key !== 'Home') return;
  e.preventDefault(); setAuto(false); v = 0; pos = e.key === 'Home' ? 0 : pos + k; announce();
});
btn.addEventListener('click', () => { v = 0; setAuto(!auto); });
setAuto(auto);

document.querySelectorAll('.copybtn').forEach(b => b.addEventListener('click', async () => {
  const code = b.parentElement.querySelector('code');
  try { await navigator.clipboard.writeText(code.textContent); b.textContent = '已复制'; }
  catch { getSelection().selectAllChildren(code); b.textContent = '已选中'; }
  setTimeout(() => b.textContent = '复制', 1600);
}));
