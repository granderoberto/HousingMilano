const API_BASE = "http://127.0.0.1:8000";

const qEl = document.getElementById("query");
const featuresEl = document.getElementById("features");
const missingEl = document.getElementById("missing");
const missingForm = document.getElementById("missing-form");
const priceEl = document.getElementById("price");
const explainEl = document.getElementById("explanations");

const btnParse = document.getElementById("btn-parse");
const btnPredict = document.getElementById("btn-predict");

let currentFeatures = {};
let currentMissing = [];

function renderFeatures(feats){
  if(!feats || Object.keys(feats).length===0){
    featuresEl.innerHTML = '<div class="muted">Nessuna feature trovata.</div>';
    return;
  }
  const rows = Object.entries(feats).map(([k,v])=>`<div class="row"><span>${k}</span><b>${v}</b></div>`).join("");
  featuresEl.innerHTML = rows;
}

function renderMissing(missing){
  if(!missing || missing.length===0){
    missingEl.innerHTML = '<div class="ok">Tutte le informazioni ci sono. Possiamo stimare il prezzo.</div>';
    missingForm.innerHTML = '';
    btnPredict.disabled = false;
    return;
  }
  btnPredict.disabled = true;
  missingEl.innerHTML = `<div class="warn">Mancano: ${missing.join(', ')}</div>`;
  // Build dynamic inputs (no defaults!)
  const controls = missing.map(f=>{
    switch(f){
      case 'zona':
        return `<label>Zona <input name="zona" placeholder="Es. Brera" required></label>`;
      case 'mq':
        return `<label>Metri quadri <input name="mq" type="number" min="10" max="1000" required></label>`;
      case 'locali':
        return `<label>Locali <input name="locali" type="number" min="1" max="10" required></label>`;
      case 'piano':
        return `<label>Piano <input name="piano" type="number" min="0" max="50" required></label>`;
      case 'balcone':
        return `<label>Balcone/Terrazzo
                  <select name="balcone" required>
                    <option value="" disabled selected>Seleziona…</option>
                    <option value="true">Sì</option>
                    <option value="false">No</option>
                  </select>
                </label>`;
      case 'ascensore':
        return `<label>Ascensore
                  <select name="ascensore" required>
                    <option value="" disabled selected>Seleziona…</option>
                    <option value="true">Sì</option>
                    <option value="false">No</option>
                  </select>
                </label>`;
      case 'stato':
        return `<label>Stato
                  <select name="stato" required>
                    <option value="" disabled selected>Seleziona…</option>
                    <option>nuovo</option>
                    <option>ristrutturato</option>
                    <option>ottimo</option>
                    <option>buono</option>
                    <option>abitabile</option>
                    <option>da ristrutturare</option>
                  </select>
                </label>`;
      case 'vicinanza_metro':
        return `<label>Vicinanza metro
                  <select name="vicinanza_metro" required>
                    <option value="" disabled selected>Seleziona…</option>
                    <option value="true">Sì</option>
                    <option value="false">No</option>
                  </select>
                </label>`;
      default:
        return '';
    }
  }).join('');
  missingForm.innerHTML = controls + `<button class="inline" id="btn-merge">Aggiungi informazioni</button>`;
  document.getElementById('btn-merge').onclick = (e)=>{
    e.preventDefault();
    const formData = new FormData(missingForm);
    for(const [k,v] of formData.entries()){
      if(v==="") continue; // still missing
      currentFeatures[k] = (v==="true"? true : v==="false"? false : v);
    }
    // Re-render missing after merge
    renderFeatures(currentFeatures);
    // compute still-missing
    currentMissing = REQUIRED.filter(k=>!(k in currentFeatures));
    renderMissing(currentMissing);
  }
}

const REQUIRED = ['zona','mq','locali','piano','balcone','ascensore','stato','vicinanza_metro'];

btnParse.onclick = async () => {
  priceEl.textContent = '—';
  explainEl.innerHTML = '';

  const query = qEl.value.trim();
  if(!query){
    alert('Scrivi prima una descrizione.');
    return;
  }
  const res = await fetch(`${API_BASE}/api/parse`, {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({query})
  });
  const data = await res.json();
  currentFeatures = data.features || {};
  currentMissing = data.missing || [];
  renderFeatures(currentFeatures);
  renderMissing(currentMissing);
  if(data.follow_up){
    missingEl.insertAdjacentHTML('beforeend', `<p class="follow">${data.follow_up}</p>`);
  }
};

btnPredict.onclick = async () => {
  const present = Object.keys(currentFeatures);
  const stillMissing = REQUIRED.filter(k=>!present.includes(k));
  if(stillMissing.length>0){
    alert('Mancano ancora: ' + stillMissing.join(', '));
    return;
  }
  // Coerce numerics locally for immediate validation UX
  ['mq','locali','piano'].forEach(k=>{
    if(typeof currentFeatures[k] === 'string') currentFeatures[k] = Number(currentFeatures[k]);
  });
  const res = await fetch(`${API_BASE}/api/predict`, {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({features: currentFeatures})
  });
  if(!res.ok){
    const err = await res.json();
    alert('Errore: ' + (err.detail?.error || JSON.stringify(err)));
    return;
  }
  const data = await res.json();
  priceEl.textContent = new Intl.NumberFormat('it-IT', {style:'currency', currency:'EUR', maximumFractionDigits:0}).format(data.predicted_price);

  const ex = data.explanations || {};
  explainEl.innerHTML = Object.entries(ex).map(([k,v])=> `<div class="tag ${v==='+'?'pos':v==='-'?'neg':'neu'}">${k}: ${v}</div>`).join('');
};