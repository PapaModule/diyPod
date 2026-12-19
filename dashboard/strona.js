// Wspólne dla dashboardu i strony projektu: kółko jako menu i podgląd 3D obudowy.
{
// ?v=… ze znacznika script przechodzi na doczytywane pliki, żeby przeglądarka nie brała starych z pamięci
const base = document.currentScript.dataset.base || '', v = new URL(document.currentScript.src).search, $ = i => document.getElementById(i);
const a = [...document.querySelectorAll('.scr a')]; let n = 0;
const go = d => { n = (n + d + a.length) % a.length; a.forEach((e, i) => e.classList.toggle('on', i === n)); };
$('up').addEventListener('click', () => go(-1));
$('down').addEventListener('click', () => go(1));
$('ok').addEventListener('click', () => document.querySelector(a[n].getAttribute('href')).scrollIntoView());
// model 3D ładuje się dopiero blisko ekranu; gdy się nie uda, zostaje obrazek
const load = u => new Promise((ok, no) => { const e = document.createElement('script'); e.src = u; e.onload = ok; e.onerror = no; document.head.append(e); });
const near = new IntersectionObserver(async es => {
  if (!es.some(e => e.isIntersecting)) return;
  near.disconnect();
  try {
    const [d] = await Promise.all([fetch(base + 'obudowa.json' + v).then(r => r.json()), load('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js'), load(base + 'obudowa.js' + v)]);
    $('model').hidden = false;
    const set = showCase($('model'), d, base + 'ekran.png' + v);
    $('still').hidden = true; $('ctl').hidden = false;
    let open = 1; const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
    const kind = k => { set({ kind: k }); for (const x of ['24', '20']) $('m-' + x).setAttribute('aria-pressed', x === k); };
    $('m-24').onclick = () => kind('24'); $('m-20').onclick = () => kind('20');
    $('m-open').onclick = () => {
      const from = open, to = open = 1 - open, t0 = performance.now();
      $('m-open').textContent = to ? 'Złóż' : 'Rozłóż';
      const step = t => { const q = calm ? 1 : Math.min(1, Math.max(0, (t - t0) / 450)); set({ open: from + (to - from) * q * q * (3 - 2 * q) }); if (q < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    };
  } catch { $('model').hidden = true; $('still').hidden = false; }
}, { rootMargin: '400px' });
near.observe($('obudowa'));
}
