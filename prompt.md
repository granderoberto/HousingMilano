NLP# 🏠 Prompt – Real Estate SPA Milano (FastAPI + AI NLP + ML Model)

**Obiettivo:**  
Crea un progetto *completo e funzionante* in meno di **45 minuti** per un sito web Single Page Application (SPA) dedicato a un’agenzia immobiliare di Milano.  
Il sito deve permettere di stimare il **prezzo di un immobile** partendo da una **frase in linguaggio naturale** scritta dall’utente, interpretata tramite AI (NLP), e deve offrire un’interfaccia utente semplice e pulita.

---

## ⚙️ Specifiche tecniche

### 🔹 Architettura generale
- **Frontend (SPA)**
  - File: `index.html`, `app.js`, `styles.css`
  - Design semplice, responsivo, moderno
  - Campo di testo per la frase utente (es. “cerco un bilocale di 60 mq in zona Navigli con balcone”)
  - Mostra:
    - Le feature interpretate
    - Il prezzo stimato
    - Domande di chiarimento se mancano informazioni
  - Tutto avviene in pagina senza ricarica (SPA pura)

- **Backend (Python + FastAPI o Flask)**
  - Struttura simile a un progetto precedente (First-ML)
  - Carica un modello `.pkl` addestrato su “Milano Housing”
  - Espone API REST per:
    1. Interpretare la frase NLP
    2. Predire il prezzo in base alle feature estratte
  - Tutte le risposte in formato JSON
  - Documentazione API automatica (FastAPI → /docs)

---

## 🧠 Requisiti AI / NLP

- L’AI deve interpretare **frasi in linguaggio naturale** e **estrarre le feature**:
  - `zona`, `metri quadri`, `locali`, `piano`, `balcone/terrazzo`, `ascensore`, `stato`, `vicinanza metro`
- **Mai usare valori di default.**
  - Se una feature manca o non è chiara, l’AI deve chiedere chiarimenti (“Non ho capito la metratura, puoi specificarla?”)
- Tutte le feature estratte devono essere passate al modello per la stima del prezzo.

---

## 🤖 Modello ML

- Addestrato in un file `.ipynb` usando il dataset **“milano_housing_02_2_23.xlsx”**
- Il file `clean_data.py` può essere usato per il preprocessing
- Modello di regressione (es. RandomForest, XGBoost)
- Salvato come `model.pkl` e caricato dal backend all’avvio

---

## 🚀 Funzionalità principali (devono funzionare subito)

1. **AI NLP:**  
   - Capisce le frasi e ne estrae le feature corrette  
   - Se mancano dati → fa domande per chiarire  
   - Nessun valore di default mai inserito

2. **Modello ML:**  
   - Caricato e usato per stimare il prezzo  
   - Restituisce un prezzo realistico in euro

3. **Interfaccia SPA:**  
   - Input testuale → risposta con feature + prezzo + eventuali domande  
   - Interazione fluida, senza refresh

⏱ Tutto deve essere eseguibile e testabile **entro 45 minuti** (da setup a predizione funzionante).

---

## 📡 API richieste

### `POST /api/parse`
**Body:**
```json
{ "query": "cerco un trilocale in zona Brera con 90 mq e balcone" }
```
**Response:**
```json
{
  "features": {
    "zona": "Brera",
    "locali": 3,
    "mq": 90,
    "balcone": true
  },
  "missing": ["piano"],
  "follow_up": "A che piano si trova l'appartamento?"
}
```

---

### `POST /api/predict`
**Body:**
```json
{
  "features": {
    "zona": "Brera",
    "locali": 3,
    "mq": 90,
    "balcone": true,
    "piano": 2
  }
}
```
**Response:**
```json
{
  "predicted_price": 725000,
  "explanations": {
    "mq": "+",
    "zona": "+",
    "piano": "-",
    "balcone": "+"
  }
}
```

---

## 📁 Struttura consigliata

```
real-estate-spa/
├─ backend/
│  ├─ app.py
│  ├─ nlp/
│  │  ├─ parser.py
│  │  └─ rules.json
│  ├─ ml/
│  │  ├─ model.pkl
│  │  └─ preprocess.pkl
│  ├─ data/
│  │  ├─ milano_housing_02_2_23.xlsx
│  │  └─ clean_data.py
│  ├─ services/
│  │  ├─ predict_service.py
│  │  └─ nlp_service.py
│  └─ requirements.txt
│
├─ frontend/
│  ├─ index.html
│  ├─ app.js
│  └─ styles.css
│
├─ ml/
│  ├─ training.ipynb
│  └─ export_model.py
│
└─ README.md
```

---

## 📊 Notebook ML
- EDA + cleaning (usa clean_data.py)
- Feature engineering (zone, mq, piano, servizi, ecc.)
- Training (RF o XGBoost)
- Export modello `.pkl`
- Pipeline coerente con il backend

---

## 💬 Flusso utente
1. Utente scrive:
   > “Cerco un bilocale di 60 mq a Porta Romana con ascensore”
2. AI estrae:
   ```json
   { "zona": "Porta Romana", "locali": 2, "mq": 60, "ascensore": true }
   ```
3. Backend risponde:
   > Prezzo stimato: **€410.000**
4. Se mancano info (es. “Cerco casa a Milano con balcone”):
   > “Non ho capito i metri quadri e la zona. Puoi specificarli?”

---

## 🧩 Da escludere
- Login / registrazione
- Caricamento nuove case
- Gestione utenti o admin

---

## ✅ Obiettivo finale
Entro 45 minuti il progetto deve:
- Permettere input naturale → parsing AI → predizione prezzo
- Funzionare in locale con:
  ```bash
  pip install -r requirements.txt
  uvicorn app:app --reload
  ```
  e apertura di `frontend/index.html` nel browser
- Nessun valore di default nel parsing  
- AI che chiede chiarimenti se serve  

---

📦 **Risultato atteso:**  
Un progetto funzionante (frontend + backend + modello ML) per stimare il prezzo degli immobili a Milano basandosi su frasi naturali, con UI minimale e pipeline completa.