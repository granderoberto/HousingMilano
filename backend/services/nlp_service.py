import json
import os
from typing import Dict, List, Tuple

from nlp_mi.parser import ItalianRealEstateParser  # <-- nuovo import

RULES_PATH = os.path.join(os.path.dirname(__file__), "..", "nlp_mi", "rules.json")

# Load rules once
if os.path.exists(RULES_PATH):
    with open(RULES_PATH, "r", encoding="utf-8") as f:
        RULES = json.load(f)
else:
    # Fallback embedded rules (zones + synonyms). Not used as defaults for features, only for parsing.
    RULES = {
        "zones": [
            "Brera","Navigli","Porta Romana","Isola","Porta Venezia","Città Studi","Lambrate",
            "Bicocca","Sempione","CityLife","Duomo","Garibaldi","Magenta","Loreto","Niguarda",
            "San Siro","Fiera","Tre Torri","Porta Genova","Ticinese","NoLo","Buenos Aires"
        ],
        "zone_synonyms": {
            "city life": "CityLife",
            "porta genova": "Porta Genova",
            "corso buenos aires": "Buenos Aires",
            "no lo": "NoLo",
            "citta studi": "Città Studi"
        },
        "state_aliases": {
            "nuovo": "nuovo",
            "ristrutturato": "ristrutturato",
            "ottimo": "ottimo",
            "buono": "buono",
            "abitabile": "abitabile",
            "da ristrutturare": "da ristrutturare"
        }
    }

PARSER = ItalianRealEstateParser(RULES)

REQUIRED = ["zona", "mq", "locali", "piano", "balcone", "ascensore", "stato", "vicinanza_metro"]


def parse_query(text: str) -> Tuple[Dict, List[str], str]:
    """Parse NL text and return (features, missing, follow_up).
    No defaults: only explicit info is extracted.
    """
    features = PARSER.extract(text)
    missing = [k for k in REQUIRED if k not in features]

    if missing:
        # Build a concise, friendly follow-up question in Italian
        q_parts = []
        prompts = {
            "zona": "In quale zona di Milano?",
            "mq": "Quanti metri quadri?",
            "locali": "Quanti locali?",
            "piano": "A che piano si trova?",
            "balcone": "C’è balcone o terrazzo?",
            "ascensore": "C’è l’ascensore?",
            "stato": "Qual è lo stato dell’immobile (nuovo, ristrutturato, buono, da ristrutturare)?",
            "vicinanza_metro": "È vicino alla metro?"
        }
        for m in missing:
            q_parts.append(prompts[m])
        follow_up = " ".join(q_parts)
    else:
        follow_up = "Tutto chiaro. Posso stimare il prezzo."

    return features, missing, follow_up