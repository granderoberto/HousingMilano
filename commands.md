## **🧭 1. Posizionati nella cartella del progetto**

Apri il Terminale e vai nella cartella **backend**:

cd "/Users/roberto/Documents/Scuola/A.S. 2025-2026/Informatica/SPA e NLP - Housing Milano/backend"

## **🐍 2. Crea e attiva un ambiente virtuale**

python3 -m venv .venv
source .venv/bin/activate

Se funziona, dovresti vedere qualcosa tipo:
(.venv) MacBook-Pro:backend user$


## **📦 3. Installa tutte le dipendenze**

pip install -r requirements.txt



## **🚀 4. Avvia il server FastAPI**

## uvicorn app:app --reload

Dovresti vedere in console qualcosa tipo:

INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.

➡️ Apri ora nel browser:

**http://127.0.0.1:8000/docs**

Vedrai la documentazione Swagger (API testabili da lì).



## **🌐 5. Avvia il frontend**

Apri il file **frontend/index.html** in Safari, Chrome o VS Code Live Server.

* Se doppio-clicchi, il browser lo aprirà via **file:///**
* Oppure da terminale: open ../frontend/index.html
