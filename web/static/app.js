'use strict';

const el = (id) => document.getElementById(id);
const fmt = (x) => (x === null || x === undefined || Number.isNaN(Number(x))) ? '—' : `${(Number(x) * 100).toFixed(2)} %`;
const samples = {
  phish: 'URGENT: Your account has been suspended. Verify your password immediately at http://198.51.100.12/login/verify to restore access.',
  legit: 'Bonjour, la réunion du projet est prévue jeudi à 14 h dans la salle habituelle. Merci de préparer les slides. Cordialement, équipe projet.'
};
let currentBatch = [];
let lastAnalysis = false;
let lastPayload = null;

function switchTab(name) {
  document.querySelectorAll('[data-tab]').forEach(btn => {
    const yes = btn.dataset.tab === name;
    btn.classList.toggle('active', yes);
    btn.setAttribute('aria-selected', String(yes));
  });
  document.querySelectorAll('.tab-panel').forEach(panel => { panel.hidden = panel.id !== `panel-${name}`; });
}
document.querySelectorAll('[data-tab]').forEach(btn => btn.addEventListener('click', () => switchTab(btn.dataset.tab)));
function showError(id, message) { const node = el(id); node.hidden = !message; node.textContent = message || ''; }
function formData() { return new FormData(el('email-form')); }
function addLine(list, content) { const li = document.createElement('li'); li.textContent = content; list.appendChild(li); }
function listFill(id, arr, empty) {
  const target = el(id); target.replaceChildren();
  const xs = Array.isArray(arr) && arr.length ? arr : [empty];
  xs.forEach(x => addLine(target, x));
}
function setLoading(button, yes, text) {
  if (!button.dataset.normal) button.dataset.normal = button.textContent;
  button.disabled = yes;
  button.textContent = yes ? text : button.dataset.normal;
}
async function apiPost(path, payload) {
  const response = await fetch(path, {method: 'POST', body: payload});
  if (!response.ok) {
    let error = 'Impossible de traiter la demande.';
    try { const j = await response.json(); error = typeof j.detail === 'string' ? j.detail : error; } catch (_) { /* no-op */ }
    throw new Error(error);
  }
  return response;
}
function renderResult(result) {
  el('result-empty').hidden = true;
  el('result-content').hidden = false;
  el('detail-grid').hidden = false;
  const suspect = result.risk_score >= .5;
  el('verdict-card').classList.toggle('suspect', suspect);
  el('verdict-card').classList.toggle('benign', !suspect);
  el('verdict-text').textContent = result.verdict;
  el('result-context').textContent = `${result.mode} · ${result.data_origin === 'real' ? 'Corpus publics' : 'Modèle de démonstration'}`;
  el('risk-number').textContent = fmt(result.risk_score);
  el('risk-bar').style.width = `${Math.max(0, Math.min(100, result.risk_score * 100))}%`;
  el('risk-bar').style.backgroundColor = suspect ? '#a43c3c' : '#2d7961';
  const scores = [
    ['Baseline TF-IDF + LR', result.baseline_score],
    ['Embeddings LSA + LR', result.text_score],
    ['DistilBERT (complémentaire)', result.distilbert_score],
    ['Modèle URL XGBoost', result.url_score],
    ['Fusion / risque global', result.risk_score]
  ];
  const block = el('score-list'); block.replaceChildren();
  for (const [name, value] of scores) {
    const row = document.createElement('div'); row.className = 'score-item';
    const left = document.createElement('span'); left.textContent = name;
    const right = document.createElement('strong'); right.textContent = fmt(value);
    row.append(left, right); block.appendChild(row);
  }
  listFill('signal-list', result.signals, 'Aucun indice lexical simple détecté.');
  listFill('urls-list', (result.urls || []).map(u => `${u.url} — ${fmt(u.score)}`), 'Aucune URL trouvée.');
  listFill('advice-list', result.advice, 'Vérifiez toujours le message par un canal indépendant.');
}
el('email-form').addEventListener('submit', async (event) => {
  event.preventDefault(); showError('email-error', '');
  const button = el('analyze-btn'); setLoading(button, true, 'Analyse en cours…');
  try {
    const current = formData();
    const response = await apiPost('/webapi/analyze', current);
    renderResult(await response.json());
    lastPayload = formData();
    lastAnalysis = true;
  } catch (error) { showError('email-error', error.message); }
  finally { setLoading(button, false); }
});
el('clear-btn').addEventListener('click', () => {
  el('email-form').reset(); el('result-content').hidden = true;
  el('detail-grid').hidden = true; el('result-empty').hidden = false;
  showError('email-error', ''); lastAnalysis = false; lastPayload = null;
});
el('sample-phish').addEventListener('click', () => { el('clear-btn').click(); el('email-text').value = samples.phish; });
el('sample-legit').addEventListener('click', () => { el('clear-btn').click(); el('email-text').value = samples.legit; });
el('report-btn').addEventListener('click', async () => {
  if (!lastAnalysis) return;
  const button = el('report-btn'); setLoading(button, true, 'Création du rapport…');
  try {
    const response = await apiPost('/webapi/report', lastPayload || formData());
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a'); link.href = url; link.download = 'Rapport_Analyse_PhishFusion.pdf';
    document.body.appendChild(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (error) { showError('email-error', error.message); }
  finally { setLoading(button, false); }
});

function makeCell(tr, val) { const td = document.createElement('td'); td.textContent = String(val ?? '—'); tr.appendChild(td); }
function renderBatch(rows) {
  const table = el('batch-table'); table.hidden = false;
  const tbody = table.querySelector('tbody'); tbody.replaceChildren();
  rows.forEach(row => { const tr = document.createElement('tr');
    [row.row, row.verdict, fmt(row.risk_score), fmt(row.text_score), fmt(row.url_score)]
      .forEach(v => makeCell(tr, v)); tbody.appendChild(tr);
  });
}
el('batch-form').addEventListener('submit', async (event) => {
  event.preventDefault(); showError('batch-error', '');
  const button = el('batch-btn'); setLoading(button, true, 'Analyse en cours…');
  try {
    const response = await apiPost('/webapi/batch', new FormData(el('batch-form')));
    const data = await response.json(); currentBatch = data.rows;
    renderBatch(currentBatch); el('export-csv').hidden = false;
    el('batch-result-note').textContent = `${data.count} messages examinés. ${data.note}`;
  } catch (error) { showError('batch-error', error.message); }
  finally { setLoading(button, false); }
});
el('export-csv').addEventListener('click', () => {
  const headers = ['Ligne', 'Verdict', 'Risque', 'Texte', 'URL'];
  function cell(value) {
    let str = String(value ?? '');
    if (/^[=+\-@\t\r]/.test(str)) str = `'${str}`;
    return '"' + str.replaceAll('"', '""') + '"';
  }
  const lines = [headers, ...currentBatch.map(x => [x.row, x.verdict, x.risk_score, x.text_score, x.url_score])];
  const csv = '\ufeff' + lines.map(row => row.map(cell).join(',')).join('\r\n');
  const url = URL.createObjectURL(new Blob([csv], {type:'text/csv;charset=utf-8'}));
  const a = document.createElement('a'); a.href=url; a.download='Resultats_PhishFusion.csv';
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(url),1000);
});

function fillMetrics(tableId, source, labels) {
  const tbody = el(tableId).querySelector('tbody'); tbody.replaceChildren();
  let found = 0;
  labels.forEach(([key, name]) => {
    const m = source?.[key]; if (!m) return; found++;
    const tr = document.createElement('tr');
    [name, m.n_test ?? '—', fmt(m.accuracy), fmt(m.macro_f1), fmt(m.recall_phishing), fmt(m.fpr), fmt(m.pr_auc)]
      .forEach(v => makeCell(tr,v)); tbody.appendChild(tr);
  });
  if (!found) { const tr=document.createElement('tr'); const td=document.createElement('td');
    td.colSpan=7; td.textContent='Aucune métrique disponible pour cette version.';
    tr.appendChild(td); tbody.appendChild(tr); }
}
async function loadStatus() {
  try {
    const response = await fetch('/webapi/status', {cache: 'no-store'});
    if (!response.ok) throw new Error('Statut non disponible');
    const data = await response.json(); const model = data.model;
    el('model-state').textContent = model.label;
    el('model-state').classList.toggle('demo', model.kind === 'demo');
    el('metrics-kind').textContent = model.kind === 'real' ? 'Corpus publics' : 'Démonstration';
    el('metrics-warning').textContent = model.kind === 'real'
      ? 'Métriques du modèle réel actif, issues des corpus déclarés. Scores non calibrés et validation externe à compléter.'
      : 'Métriques du modèle de démonstration actif. Les résultats V4 observés sont présentés séparément et ne correspondent pas au modèle actif.';
    fillMetrics('metrics-table', data.active_metrics, [
      ['text_baseline','TF-IDF + régression logistique'],
      ['text_embeddings_lsa','Embeddings LSA + classificateur'],
      ['url_xgboost','Modèle URL XGBoost']
    ]);
    fillMetrics('fusion-table', data.observed_metrics?.fusion, [
      ['text_only','Texte seul'], ['url_only','URL seule'], ['fusion','Fusion texte + URL']
    ]);
    const p = data.provenance || {};
    el('source-box').textContent = `Corpus e-mail : ${p.email_source || 'non renseigné'}\n` +
      `Corpus URL : ${p.url_source || 'non renseigné'}\n` +
      `ISCX-URL2016 officiel utilisé : ${p.iscx_original_used ? 'oui' : 'non confirmé / non'}\n` +
      `Audit des labels : ${p.label_scope || 'non documenté'}`;
    el('source-box').style.whiteSpace = 'pre-line';
  } catch (error) {
    el('model-state').textContent = 'Statut indisponible';
    el('metrics-warning').textContent = 'Impossible de charger les métriques de cette installation.';
  }
}
loadStatus();


// ISCX-URL2016 numeric-feature benchmark: deliberately separate from live raw-URL analysis.
async function loadISCX() {
  try {
    const response = await fetch('/webapi/iscx-benchmark', {cache:'no-store'});
    if (!response.ok) throw new Error('Benchmark indisponible');
    const m = await response.json();
    const label=el('iscx-status');
    if (!m.available) { label.textContent=m.message; return; }
    label.textContent = `Variables : ${m.feature_count} · Doublons supprimés : ${m.duplicates_removed} · Test : ${m.xgboost.n_test} lignes. Source CIC : ${m.source_documentee_par_capture ? 'portail documenté par capture' : 'à documenter'} ; empreinte officielle du fournisseur non disponible.`;
    const tbody=el('iscx-metrics').querySelector('tbody');tbody.replaceChildren();
    for (const [name,obj] of [['Logistic Regression',m.baseline],['XGBoost ISCX',m.xgboost]]) {
      const tr=document.createElement('tr');
      [name,obj.n_test,fmt(obj.accuracy),fmt(obj.macro_f1),fmt(obj.recall_phishing),fmt(obj.fpr),fmt(obj.pr_auc)].forEach(x=>makeCell(tr,x));
      tbody.appendChild(tr);
    }
  } catch (e) { el('iscx-status').textContent='Impossible de charger le benchmark ISCX.'; }
}
loadISCX();
el('iscx-form').addEventListener('submit', async event => {
  event.preventDefault();showError('iscx-error','');
  const b=el('iscx-button');setLoading(b,true,'Calcul en cours…');
  try {
    const response=await apiPost('/webapi/iscx-predict-features',new FormData(el('iscx-form')));
    const data=await response.json();
    const tbody=el('iscx-results').querySelector('tbody');tbody.replaceChildren();
    data.rows.forEach(x=>{const tr=document.createElement('tr');[x.row,x.prediction,fmt(x.probability)].forEach(v=>makeCell(tr,v));tbody.appendChild(tr);});
    el('iscx-results').hidden=false;el('iscx-note').textContent=data.note;
  } catch (e) {showError('iscx-error',e.message);}
  finally {setLoading(b,false);}
});
