
from typing import Dict, Any, Tuple, List
RULES = [
    {"if": ["chest pain", "shortness of breath"], "level": "red", "why": "Chest pain + SOB"},
    {"if": ["severe headache", "weakness", "numbness"], "level": "red", "why": "Possible neuro red flags"},
    {"if": ["fever", "rigors", "confusion"], "level": "red", "why": "Possible sepsis"},
    {"if": ["blood in urine", "pain"], "level": "red", "why": "Hematuria with pain"},
]
def assess_risk_from_text(text: str) -> Tuple[str, List[str]]:
    t = text.lower(); hits = []
    for r in RULES:
        if all(term in t for term in r["if"]): hits.append(r["why"])
    return ("red", hits) if hits else ("green", [])
def assess_risk(reason: str, answers: Dict[str, Any]) -> Tuple[str, List[str]]:
    present_text = reason + " " + " ".join([k.replace("_"," ") for k,v in answers.items() if isinstance(v, bool) and v])
    return assess_risk_from_text(present_text)
