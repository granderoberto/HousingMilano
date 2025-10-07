import os
from typing import Dict, Any, Tuple

import joblib
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "ml", "model.pkl")
EXPORT_PY = os.path.join(BASE_DIR, "ml", "export_model.py")

# Tutte obbligatorie (no default policy)
REQUIRED_FEATURES = [
    "zona", "mq", "locali", "piano", "balcone", "ascensore", "stato", "vicinanza_metro"
]

_model = None  # type: Any

_zone_power: Dict[str, int] = {
    "Duomo": 5,
    "CityLife": 5,
    "Garibaldi": 4,
    "Brera": 4,
    "Magenta": 4,
    "Porta Romana": 3,
    "Porta Venezia": 3,
    "Navigli": 3,
    "Sempione": 3,
    "Tre Torri": 3,
    "Città Studi": 2,
    "Lambrate": 2,
    "Loreto": 2,
    "San Siro": 2,
    "Buenos Aires": 2,
    "Isola": 3,
    "Fiera": 3,
    "Ticinese": 3,
    "Bicocca": 1,
    "Niguarda": 1,
    "NoLo": 2,
}


def ensure_model() -> None:
    """
    Carica il modello se presente. Se manca, esegue export_model.py che costruisce
    un modello sintetico realistico e poi lo ricarica.
    """
    global _model
    if os.path.exists(MODEL_PATH):
        _model = joblib.load(MODEL_PATH)
        return

    # Compila il modello sintetico al volo
    import runpy  # import locale per evitare false positività Pylance
    runpy.run_path(EXPORT_PY, run_name="__main__")
    _model = joblib.load(MODEL_PATH)


# ---------- Coercizioni sicure di tipi ----------

_TRUE = {"true", "si", "sì", "1", "yes", "y"}
_FALSE = {"false", "no", "0", "n"}


def _coerce_bool(val: Any, field: str) -> bool:
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, np.integer)):
        return bool(val)
    if isinstance(val, str):
        t = val.strip().lower()
        if t in _TRUE:
            return True
        if t in _FALSE:
            return False
    raise ValueError(f"Valore booleano non valido per {field}: {val!r}")


def _coerce_num(val: Any, field: str) -> float:
    if isinstance(val, (int, float, np.integer, np.floating)):
        return float(val)
    if isinstance(val, str):
        t = val.strip().replace(",", ".")
        return float(t)  # solleva ValueError se non numerico
    raise ValueError(f"Valore numerico non valido per {field}: {val!r}")


def _coerce_str(val: Any, field: str) -> str:
    if isinstance(val, str):
        return val.strip()
    # se qualcun* manda un bool/numerico per 'zona' o 'stato', consideriamolo errore
    raise ValueError(f"Valore testuale non valido per {field}: {val!r}")


def _to_frame(features: Dict[str, Any]) -> pd.DataFrame:
    """
    Converte il dict in DataFrame a riga singola con tipi coerenti, senza inventare default.
    Lancia ValueError se un tipo è invalido.
    """
    # Copia per non mutare l’input
    f = dict(features)

    # Coercizioni forti e leggibili per Pylance
    f["zona"] = _coerce_str(f["zona"], "zona")
    f["stato"] = _coerce_str(f["stato"], "stato")

    f["mq"] = _coerce_num(f["mq"], "mq")
    f["locali"] = int(_coerce_num(f["locali"], "locali"))
    f["piano"] = int(_coerce_num(f["piano"], "piano"))

    f["balcone"] = _coerce_bool(f["balcone"], "balcone")
    f["ascensore"] = _coerce_bool(f["ascensore"], "ascensore")
    f["vicinanza_metro"] = _coerce_bool(f["vicinanza_metro"], "vicinanza_metro")

    return pd.DataFrame([f])


def _signs(features: Dict[str, Any]) -> Dict[str, str]:
    signs: Dict[str, str] = {}
    signs["mq"] = "+"
    zona = features.get("zona")
    if isinstance(zona, str) and zona in _zone_power:
        power = _zone_power[zona]
        signs["zona"] = "+" if power >= 3 else ("±" if power == 2 else "-")
    else:
        signs["zona"] = "+"

    try:
        piano = int(features.get("piano", 0))
    except Exception:
        piano = 0
    asc = bool(features.get("ascensore", False))
    if asc:
        signs["piano"] = "+" if piano > 0 else "±"
    else:
        signs["piano"] = "-" if piano >= 4 else "±"

    signs["balcone"] = "+" if bool(features.get("balcone", False)) else "-"
    signs["ascensore"] = "+" if bool(features.get("ascensore", False)) else "-"
    signs["vicinanza_metro"] = "+" if bool(features.get("vicinanza_metro", False)) else "-"

    stato = str(features.get("stato", "")).lower()
    if stato in {"nuovo", "ristrutturato", "ottimo"}:
        signs["stato"] = "+"
    elif stato in {"da ristrutturare"}:
        signs["stato"] = "-"
    else:
        signs["stato"] = "±"

    return signs


def predict_price(features: Dict[str, Any]) -> Dict[str, Any]:
    """
    Predice il prezzo (euro) e restituisce anche segni esplicativi.
    """
    global _model
    if _model is None:
        ensure_model()

    df = _to_frame(features)
    pred = float(_model.predict(df)[0])  # type: ignore[attr-defined]
    pred = float(int(np.round(pred / 1000.0)) * 1000)

    return {"predicted_price": pred, "explanations": _signs(features)}