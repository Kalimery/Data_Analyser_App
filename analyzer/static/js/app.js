(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const esc = t => t.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  const colorize = t => esc(t).split('\n').map(l => l.startsWith('#') ? `<span class="t-c">${l}</span>` : l.replace(/( : )(.+)$/, '$1<span class="t-v">$2</span>')).join('\n');

  $('#sbToggle')?.addEventListener('click', () => $('#sidebar').classList.toggle('open'));

  window.renderTrend = function (canvas, d) {
    const n = d.values.length, h = d.forecast.length, pad = k => Array(k).fill(null);
    if (canvas._chart) canvas._chart.destroy();
    canvas._chart = new Chart(canvas, {
      type: 'line',
      data: { labels: d.labels.concat(d.future_labels), datasets: [
        { label: 'Valeurs réelles', data: d.values.concat(pad(h)), borderColor: '#2563eb', backgroundColor: '#2563eb', pointRadius: 3, tension: .2 },
        { label: 'Valeurs prédites', data: pad(n - 1).concat([d.values[n - 1]], d.forecast), borderColor: '#f59e0b', backgroundColor: '#f59e0b', borderDash: [6, 4], pointRadius: 3 },
        { label: 'Ligne de tendance', data: d.trend, borderColor: '#10b981', borderDash: [2, 3], pointRadius: 0, borderWidth: 2 }] },
      options: { responsive: true, maintainAspectRatio: false,
        plugins: { title: { display: true, text: 'Évolution de ' + d.y_label }, legend: { position: 'top' } },
        scales: { x: { title: { display: true, text: d.x_label } }, y: { title: { display: true, text: d.y_label } } } } });
  };
  document.querySelectorAll('canvas[data-trend]').forEach(c => renderTrend(c, JSON.parse(document.getElementById(c.dataset.trend).textContent)));

  const out = $('#outPre'); if (out) out.innerHTML = colorize(out.dataset.raw);

  document.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); const o = b.innerHTML; b.textContent = 'Copié !'; setTimeout(() => b.innerHTML = o, 1500); } catch (e) { alert('Copie impossible.'); }
  }));

  const kind = $('#kindSel');
  if (kind) { const sync = () => $('#rWrap').classList.toggle('d-none', ['factorielle', 'permutation'].includes(kind.value)); kind.addEventListener('change', sync); sync(); }

  const form = $('#quickForm');
  if (!form) return;
  const fi = $('#fileInput'), fn = $('#fileName'), fc = $('#fileClear'), err = $('#quickErr'), nIn = $('#nInput');
  const showErr = m => { err.textContent = m; err.classList.remove('d-none'); };
  const clearFile = () => { fi.value = ''; fn.textContent = 'Aucun fichier choisi'; fc.classList.add('d-none'); };
  fi.addEventListener('change', () => {
    err.classList.add('d-none'); const f = fi.files[0]; if (!f) return clearFile();
    if (!['csv', 'xlsx', 'xls'].includes(f.name.split('.').pop().toLowerCase())) { clearFile(); return showErr('Format non supporté : utilisez .csv, .xlsx ou .xls.'); }
    if (f.size > 10 * 1024 * 1024) { clearFile(); return showErr('Fichier trop volumineux (10 Mo maximum).'); }
    fn.textContent = f.name; fc.classList.remove('d-none');
  });
  fc.addEventListener('click', clearFile);

  form.addEventListener('submit', async e => {
    e.preventDefault(); err.classList.add('d-none');
    const n = nIn.value.trim();
    if (n && !/^\d+$/.test(n)) return showErr('Le nombre doit être un entier positif ou nul.');
    if (!n && !fi.files[0]) return showErr('Saisissez un nombre ou choisissez un fichier Excel / CSV.');
    const btn = $('#quickBtn'); btn.disabled = true;
    try {
      const r = await fetch(form.dataset.url, { method: 'POST', body: new FormData(form) });
      const d = await r.json();
      if (!r.ok) return showErr(d.error || 'Erreur inattendue.');
      $('#outPre').innerHTML = colorize(d.output);
      $('#chartPane').innerHTML = d.chart ? `<img class="img-fluid" alt="Graphique" src="data:image/png;base64,${d.chart}">` : '<p class="text-muted small">Aucun graphique pour cette analyse.</p>';
      $('#dataPane').innerHTML = d.table || '<p class="text-muted small">Aucun aperçu de données.</p>';
      if (d.trend) { $('#homeChartEmpty').classList.add('d-none'); $('#homeChartBox').classList.remove('d-none'); renderTrend($('#homeChart'), d.trend); }
      $('#kpiTotal').textContent = d.kpis.total; $('#kpiData').textContent = d.kpis.datasets;
      $('#kpiToday').textContent = d.kpis.today; $('#kpiLast').textContent = d.kpis.last;
      $('#recentEmpty')?.remove();
      const tr = document.createElement('tr');
      tr.innerHTML = `<td>${esc(d.row.name)}</td><td>${esc(d.row.kind)}</td><td>${d.row.date}</td><td><span class="badge text-bg-success">${d.row.status}</span></td><td class="text-end"><a class="btn btn-sm btn-light border" href="${d.row.url}">Consulter</a></td>`;
      const body = $('#recentBody'); body.prepend(tr); while (body.children.length > 5) body.lastElementChild.remove();
      bootstrap.Tab.getOrCreateInstance($('[data-bs-target="#tabOut"]')).show();
      nIn.value = ''; clearFile();
    } catch (x) { showErr('Erreur réseau : réessayez.'); } finally { btn.disabled = false; }
  });
})();
