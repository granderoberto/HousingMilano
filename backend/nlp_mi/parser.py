import re
from typing import Dict, Any


ORDINALI = {
    "terra": 0, "rialzato": 0, "primo": 1, "secondo": 2, "terzo": 3, "quarto": 4,
    "quinto": 5, "sesto": 6, "settimo": 7, "ottavo": 8, "nono": 9, "decimo": 10,
}

LOCALE_WORDS = {
    "monolocale": 1, "bilocale": 2, "trilocale": 3, "quadrilocale": 4, "pentalocale": 5,
}

class ItalianRealEstateParser:
    def __init__(self, rules: Dict[str, Any]):
        self.zones = set([z.lower() for z in rules.get("zones", [])])
        syn = rules.get("zone_synonyms", {})
        self.zone_synonyms = {k.lower(): v for k, v in syn.items()}
        self.state_aliases = {k.lower(): v for k, v in rules.get("state_aliases", {}).items()}

    def _normalize_zone(self, z: str) -> str:
        z = z.strip()
        return " ".join([w.capitalize() if w.lower() != "città" else "Città" for w in z.split()])

    def _extract_zona(self, text: str):
        t = text.lower()
        for z in self.zones:
            if re.search(rf"\b{re.escape(z)}\b", t):
                return self._normalize_zone(z)
        for k, v in self.zone_synonyms.items():
            if re.search(rf"\b{re.escape(k)}\b", t):
                return v
        m = re.search(r"zona\s+([a-zàèéìòóù'\s]+)", t)
        if m:
            cand = " ".join(m.group(1).strip().split()[:2])
            return self._normalize_zone(cand)
        return None

    def _extract_mq(self, text: str):
        m = re.search(r"(\d{2,4})\s*(mq|m²|m2|metri|metri quadri|metriquadrati)\b", text.lower())
        return int(m.group(1)) if m else None

    def _extract_locali(self, text: str):
        t = text.lower()
        for word, n in LOCALE_WORDS.items():
            if re.search(rf"\b{word}\b", t):
                return n
        m = re.search(r"(\d)\s*(locali|stanze|camere)\b", t)
        return int(m.group(1)) if m else None

    def _extract_piano(self, text: str):
        t = text.lower()
        m = re.search(r"piano\s*(\d{1,2})\b", t)
        if m: return int(m.group(1))
        for k, v in ORDINALI.items():
            if re.search(rf"\b{k}\s*(piano)?\b", t):
                return int(v)
        return None

    def _extract_balcone(self, text: str):
        t = text.lower()
        if re.search(r"\b(senza balcone|no balcone|senza terrazzo|no terrazzo)\b", t):
            return False
        if re.search(r"\b(terrazzo|terrazza|balcone|balconi|con terrazzo|con balcone)\b", t):
            return True
        return None

    def _extract_ascensore(self, text: str):
        t = text.lower()
        if re.search(r"\b(senza ascensore|no ascensore)\b", t):
            return False
        if re.search(r"\bascensore\b", t) or "con ascensore" in t:
            return True
        return None

    def _extract_stato(self, text: str):
        t = text.lower()
        for k, v in self.state_aliases.items():
            if re.search(rf"\b{re.escape(k)}\b", t):
                return v
        for w in ["da ristrutturare","ristrutturato","nuovo","ottimo","buono","abitabile"]:
            if w in t: return w
        return None

    def _extract_metro(self, text: str):
        t = text.lower()
        if re.search(r"\b(metro|metropolitana|m1|m2|m3|m4|m5|fermata)\b", t) or "vicino alla metro" in t:
            return True
        return None


    def extract(self, text: str) -> Dict[str, Any]:
        feats: Dict[str, Any] = {}

        z = self._extract_zona(text)
        if z is not None:
            feats["zona"] = z

        mq = self._extract_mq(text)
        if mq is not None:
            feats["mq"] = mq

        loc = self._extract_locali(text)
        if loc is not None:
            feats["locali"] = loc

        p = self._extract_piano(text)
        if p is not None:
            feats["piano"] = p

        b = self._extract_balcone(text)
        if b is not None:
            feats["balcone"] = bool(b)

        a = self._extract_ascensore(text)
        if a is not None:
            feats["ascensore"] = bool(a)

        s = self._extract_stato(text)
        if s is not None:
            feats["stato"] = s

        m = self._extract_metro(text)
        if m is not None:
            feats["vicinanza_metro"] = bool(m)

        return feats