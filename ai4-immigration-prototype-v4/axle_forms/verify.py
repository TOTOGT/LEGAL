"""Verification layer: completeness, conditional sections, field validation,
date arithmetic, contradictions, traceability. Pure computation over the case
record; it makes no legal judgment. Findings carry codes so tests can assert them."""
import re
from dataclasses import dataclass
from datetime import date, timedelta
from .schema import field_ids

STATES = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC PR GU VI AS MP".split())

@dataclass(frozen=True)
class Finding:
    severity: str   # "error" | "warning" | "info"
    code: str
    field_id: str
    message: str

def is_required(f, case):
    if f.get("required"):
        return True
    cond = f.get("required_if")
    if cond:
        v = case.get(cond["field"])
        return (v == cond["equals"]) if "equals" in cond else (v in cond["in"])
    return False

def valid_value(f, v):
    t = f["type"]
    if t == "anumber":
        return bool(re.fullmatch(r"\d{7,9}", str(v)))
    if t == "zip":
        return bool(re.fullmatch(r"\d{5}", str(v)))
    if t == "state":
        return str(v).upper() in STATES
    if t == "date":
        return isinstance(v, date)
    if t == "yesno":
        return v in ("yes", "no")
    if t == "enum":
        return v in f["options"]
    return isinstance(v, str) and v.strip() != ""

def anniversary(d, years):
    try:
        return d.replace(year=d.year + years)
    except ValueError:            # Feb 29 -> Feb 28 placeholder, flagged in the message
        return d.replace(year=d.year + years, day=28)

def check(schema, case, today):
    out = []
    ids = field_ids(schema)
    for fid in ids:
        vals = {e.value for e in case.values(fid)}
        if len(vals) > 1:
            out.append(Finding("error", "CONFLICT", fid, f"{fid} was given with different values: {sorted(map(str, vals))}; ask the user which is correct"))
    for fid, quote, cands in case.ambiguous:
        out.append(Finding("error", "AMBIGUOUS_DATE", fid, f"'{quote}' can be read as {[str(c) for c in cands] or 'no valid date'}; ask the user"))
    for f in schema["fields"]:
        fid = f["id"]
        entries = case.values(fid)
        if not entries:
            if is_required(f, case):
                out.append(Finding("error", "MISSING", fid, f"required field '{f['label']}' has not been provided"))
            continue
        if not valid_value(f, entries[-1].value):
            out.append(Finding("error", "INVALID", fid, f"value for '{f['label']}' is not valid for type {f['type']}"))
    dob, moved = case.get("dob"), case.get("date_moved")
    if isinstance(dob, date) and dob > today:
        out.append(Finding("error", "DOB_FUTURE", "dob", "date of birth is in the future"))
    if isinstance(dob, date) and isinstance(moved, date) and moved < dob:
        out.append(Finding("error", "MOVE_BEFORE_BIRTH", "date_moved", "move date is before date of birth"))
    if isinstance(moved, date) and moved > today:
        out.append(Finding("warning", "MOVE_IN_FUTURE", "date_moved", "move date is after today"))
    exp = case.get("card_expiry")
    if isinstance(exp, date) and isinstance(dob, date) and exp < dob:
        out.append(Finding("error", "EXPIRY_BEFORE_BIRTH", "card_expiry", "card expiry is before date of birth"))
    arr = case.get("last_entry_date")
    if isinstance(arr, date) and isinstance(dob, date) and arr < dob:
        out.append(Finding("error", "ENTRY_BEFORE_BIRTH", "last_entry_date", "arrival date is before date of birth"))
    if isinstance(arr, date) and arr > today:
        out.append(Finding("error", "ENTRY_IN_FUTURE", "last_entry_date", "arrival date is in the future"))
    adm = case.get("date_conditional_admission")
    if isinstance(adm, date) and adm > today:
        out.append(Finding("error", "ADMISSION_IN_FUTURE", "date_conditional_admission", "admission date is in the future"))
    if isinstance(adm, date) and isinstance(dob, date) and adm < dob:
        out.append(Finding("error", "ADMISSION_BEFORE_BIRTH", "date_conditional_admission", "admission date is before date of birth"))
    crx = case.get("cr_expires")
    if isinstance(crx, date) and isinstance(dob, date) and crx < dob:
        out.append(Finding("error", "CR_EXPIRY_BEFORE_BIRTH", "cr_expires", "conditional residence expiry is before date of birth"))
    for r in schema.get("date_rules", []):
        base = case.get(r["from"])
        if isinstance(base, date) and r["kind"] == "anniversary_window":
            ann = anniversary(base, r["years"])
            opens = ann - timedelta(days=r["days"])
            note = " (admission on Feb 29: anniversary date to be confirmed by counsel)" if (base.month, base.day) == (2, 29) else ""
            out.append(Finding("info", r["id"].upper(), r["from"], f"anniversary {ann}; {r['days']}-day period starts {opens}; {(opens - today).days} days from today to the start, {(ann - today).days} to the anniversary{note} ({r['status']})"))
        elif isinstance(base, date):
            if r["kind"] == "days_after":
                d = base + timedelta(days=r["days"])
                msg = f"{r['days']} days after {base} is {d}; {(d - today).days} days from today ({r['status']})"
            else:
                d = base - timedelta(days=r["days"])
                msg = f"{r['days']} days before {base} is {d}; {(d - today).days} days from today ({r['status']})"
            out.append(Finding("info", r["id"].upper(), r["from"], msg))
    for pre in ("old", "new", "mail"):
        if case.get(f"{pre}_unit_number") and not case.get(f"{pre}_unit_type"):
            out.append(Finding("error", "UNIT_TYPE_MISSING", f"{pre}_unit_type", "a unit number was given without saying whether it is an apartment, suite or floor"))
    if case.get("new_street") and case.get("old_street") and \
       (case.get("new_street"), case.get("new_zip")) == (case.get("old_street"), case.get("old_zip")):
        out.append(Finding("warning", "SAME_ADDRESS", "new_street", "new address equals the previous address"))
    return out

def checklist(schema, case):
    items = []
    for c in schema.get("checklist", []):
        w = c["when"]
        v = case.get(w["field"])
        ok = (v == w["equals"]) if "equals" in w else (v in w["in"])
        if ok:
            items.append(f"{c['item']} [{c['status']}]")
    return items

def untraced_fields(case):
    return [e.field_id for e in case.entries if e.turn is None or not e.quote]
