/* Central CT Junk Removal: shared page script */
{
const $ = i => document.getElementById(i);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const LIVE = /centralctjunkremoval\.com$/.test(location.hostname);
const D = window.CCJR || {towns: [], items: []};

/* town list for inputs */
const dl = $('townlist');
if (dl) dl.innerHTML = D.towns.map(t => `<option value="${esc(t)}">`).join('');

/* quote form: multi-step when it has .step panes, single-step otherwise */
const form = $('qform');
if (form) {
  const steps = [...form.querySelectorAll('.step[data-s]')].filter(s => !s.classList.contains('done'));
  const total = steps.length || 1;
  let step = 1;
  const chips = $('chips');
  if (chips) chips.innerHTML = D.items.map((t, i) => `<label class="chip"><input type="checkbox" id="c${i}" value="${esc(t)}"><span>${esc(t)}</span></label>`).join('');
  const picked = () => [...form.querySelectorAll('#chips input:checked')].map(e => e.value);
  const val = id => ($(id) ? $(id).value.trim() : '');
  function show() {
    form.querySelectorAll('.step').forEach(s => s.classList.toggle('on', +s.dataset.s === step));
    form.querySelectorAll('.prog i').forEach((b, i) => b.classList.toggle('on', i < Math.min(step, total)));
    if ($('qcount')) $('qcount').textContent = step <= total ? `Step ${step} of ${total}` : 'Sent';
    if ($('qback')) $('qback').hidden = step === 1 || step > total;
    if ($('qnav')) $('qnav').hidden = step > total;
    if ($('qnext')) $('qnext').textContent = step === total ? 'Send my quote request' : 'Next';
    if ($('qerr')) $('qerr').textContent = '';
  }
  function check() {
    const s = steps[step - 1] || form;
    if (s.querySelector('#chips') && !picked().length && !val('details')) return 'Pick at least one, or tell us what it is.';
    if (s.querySelector('#town') && !val('town')) return 'Which town are we coming to?';
    if (s.querySelector('#name') && !val('name')) return 'Add your name.';
    if (s.querySelector('#phone') && val('phone').replace(/\D/g, '').length < 10) return 'Add a 10-digit phone number so we can reach you.';
    return '';
  }
  form.addEventListener('submit', e => {
    const m = check();
    if (m) { e.preventDefault(); $('qerr').textContent = m; return; }
    if (step < total) { e.preventDefault(); step++; show(); save(); form.scrollIntoView({block: 'start'}); return; }
    if ($('itemsField')) $('itemsField').value = picked().join(', ');
    if (LIVE) {
      if (!form.querySelector('[name=_next]')) form.insertAdjacentHTML('afterbegin', `<input type="hidden" name="_next" value="${location.origin}/thank-you">`);
      return;
    }
    e.preventDefault();
    const first = val('name').split(' ')[0];
    const how = $('pref') ? $('pref').value : 'Text me';
    $('done').innerHTML = `<h3>Thanks, ${esc(first)}.</h3><p>Your request is in. We'll ${how === 'Call me' ? 'call' : how === 'Email me' ? 'email' : 'text'} you at ${esc(val('phone'))} with your quote. Need it sooner? Call or text <a href="tel:+18607756314">(860) 775-6314</a>.</p><button type="button" class="btn back" id="again">Start another quote</button>`;
    $('again').addEventListener('click', () => { form.reset(); if ($('thumbs')) $('thumbs').innerHTML = ''; step = 1; show(); save(); });
    step = total + 1; show(); save();
  });
  if ($('qback')) $('qback').addEventListener('click', () => { step--; show(); save(); });
  if ($('photos')) $('photos').addEventListener('change', e => {
    $('thumbs').innerHTML = '';
    [...e.target.files].slice(0, 10).forEach(f => { const i = new Image(); i.alt = ''; i.src = URL.createObjectURL(f); $('thumbs').append(i); });
  });
  const fields = () => [...form.querySelectorAll('input:not([type=file]):not([type=hidden]):not([name=_honey]),select,textarea')];
  const snap = () => ({step: step > total ? 1 : step, v: fields().map(e => [e.id, e.type === 'checkbox' ? e.checked : e.value])});
  function save() { window.claude?.hot?.snapshot?.(snap); }
  form.addEventListener('input', save);
  function start(d) {
    if (d && d.v) { d.v.forEach(([id, v]) => { const e = $(id); if (!e) return; if (e.type === 'checkbox') e.checked = v; else e.value = v; }); step = d.step || 1; }
    show();
  }
  window.claude?.hot?.ready ? window.claude.hot.ready(start) : start(window.claude?.hot?.data ?? {});
}

/* before / after slider */
document.querySelectorAll('.ba').forEach(ba => {
  const r = ba.querySelector('input[type=range]');
  const setX = p => { p = Math.max(0, Math.min(100, p)); ba.style.setProperty('--x', p + '%'); if (r) r.value = p; };
  let drag = false;
  const mv = e => { if (!drag) return; const b = ba.getBoundingClientRect(); setX((e.clientX - b.left) / b.width * 100); };
  ba.addEventListener('pointerdown', e => { drag = true; ba.setPointerCapture(e.pointerId); mv(e); });
  ba.addEventListener('pointermove', mv);
  ba.addEventListener('pointerup', () => drag = false);
  ba.addEventListener('pointercancel', () => drag = false);
  if (r) r.addEventListener('input', e => setX(+e.target.value));
});

/* town checker */
const tq = $('tq');
if (tq) tq.addEventListener('input', e => {
  const q = e.target.value.trim().toLowerCase();
  let hit = null;
  document.querySelectorAll('#tlist a').forEach(a => { const m = !!q && a.dataset.t === q; a.classList.toggle('hit', m); if (m) hit = a; });
  const r = $('tres');
  r.className = 'tres' + (hit ? ' ok' : '');
  r.innerHTML = !q ? '' : hit ? `Yes, we come to ${esc(hit.textContent)}. <a href="${hit.getAttribute('href')}">See ${esc(hit.textContent)} junk removal</a>`
    : (q.length > 2 && !D.towns.some(t => t.toLowerCase().startsWith(q)) ? `Not on our list yet. Call <a href="tel:+18607756314">(860) 775-6314</a>, we often say yes.` : '');
});
}
