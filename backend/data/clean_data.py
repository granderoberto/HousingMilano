"""Minimal helpers if you want to extend preprocessing for the real dataset."""
import re

def normalize_zone(z: str) -> str:
    z = z.strip()
    z = re.sub(r"\s+", " ", z)
    # Basic title-case with special handling
    tokens = [w.capitalize() if w.lower() != "città" else "Città" for w in z.split()]
    return " ".join(tokens)