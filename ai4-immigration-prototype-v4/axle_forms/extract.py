"""Rule-based demo extractor (English / Spanish / Portuguese).

Production would put an LLM behind the same interface; the verification layer
treats extractor output as untrusted and re-checks provenance. Ambiguous input
(e.g. 03/04/2025) is NOT guessed: it is returned as ambiguous for the user to resolve.
"""
import re
from datetime import date

MONTHS = {
 "january":1,"february":2,"march":3,"april":4,"may":5,"june":6,"july":7,"august":8,"september":9,"october":10,"november":11,"december":12,
 "enero":1,"febrero":2,"marzo":3,"abril":4,"mayo":5,"junio":6,"julio":7,"agosto":8,"septiembre":9,"setiembre":9,"octubre":10,"noviembre":11,"diciembre":12,
 "janeiro":1,"fevereiro":2,"março":3,"marco":3,"maio":5,"junho":6,"julho":7,"setembro":9,"outubro":10,"novembro":11,"dezembro":12,
}
MN = "|".join(sorted(MONTHS, key=len, reverse=True))
PAT_TEXT_DMY = re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:de\s+)?({MN})\s+(?:de\s+)?(\d{{4}})\b", re.I)
PAT_TEXT_MDY = re.compile(rf"\b({MN})\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(\d{{4}})\b", re.I)
PAT_ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
PAT_SLASH = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b")
PAT_ANUM = re.compile(r"\bA[- ]?(\d{7,9})\b", re.I)
PAT_ZIP = re.compile(r"\b(\d{5})(?:-\d{4})?\b")

def _mk(y, m, d):
    try:
        return date(y, m, d)
    except ValueError:
        return None

def find_dates(text):
    """Return list of (date|None, span_text, candidates). None means ambiguous or invalid."""
    out = []
    for m in PAT_ISO.finditer(text):
        out.append((_mk(int(m[1]), int(m[2]), int(m[3])), m[0], []))
    for m in PAT_TEXT_DMY.finditer(text):
        out.append((_mk(int(m[3]), MONTHS[m[2].lower()], int(m[1])), m[0], []))
    for m in PAT_TEXT_MDY.finditer(text):
        out.append((_mk(int(m[3]), MONTHS[m[1].lower()], int(m[2])), m[0], []))
    for m in PAT_SLASH.finditer(text):
        a, b, y = int(m[1]), int(m[2]), int(m[3])
        cands = sorted({c for c in (_mk(y, a, b), _mk(y, b, a)) if c})
        if len(cands) == 1:
            out.append((cands[0], m[0], []))   # only one valid reading, or both readings agree
        else:
            out.append((None, m[0], cands))    # invalid (no candidates) or ambiguous (two): never guessed
    return out

def find_anumbers(text):
    return [(m[1], m[0]) for m in PAT_ANUM.finditer(text)]

def find_zips(text):
    return [m[1] for m in PAT_ZIP.finditer(text)]
