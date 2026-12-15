"""Run three synthetic conversations (English, Spanish, Portuguese) end to end:
intake -> verification -> demo PDF population. All people and addresses are invented."""
import json, pathlib, sys
from datetime import date
from axle_forms.intake import Intake
from axle_forms.verify import check, checklist, untraced_fields
from axle_forms.fill import make_demo_pdf, fill_pdf, read_back

TODAY = date(2026, 11, 25)
OUT = pathlib.Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)

SCRIPTS = {
 ("AR-11", "en"): ["Rivera", "Dana", "skip", "skip", "1990-04-12", "12 Elm Street", "apartment", "4B", "Newark", "NJ", "07102", "98 Oak Avenue", "skip", "Trenton", "NJ", "08608", "skip", "skip", "skip", "skip", "skip", "November 10, 2026"],
 ("I-751", "es"): ["Morales", "Lucía", "skip", "A123456789", "3 de agosto de 1985", "Colombia", "Colombia", "14 de junio de 2023", "Bogotá", "2027-01-15", "500 Calle Falsa", "Paterson", "NJ", "07501"],
 ("I-829", "pt"): ["Souza", "Marcos", "skip", "A987654321", "12 de maio de 1992", "Brasil", "Brasil", "3 de março de 2025", "77 Rua Sintética", "Newark", "NJ", "07102"],
}

def run(form_id, lang, replies):
    it = Intake(form_id, lang)
    log = []
    for r in replies:
        q = it.question()
        if q is None:
            break
        if r == "skip":
            it.skip(); log.append((q, "(skipped)")); continue
        err = it.answer(r)
        log.append((q, r + (f"   -> {err}" if err else "")))
    schema = it.schema
    findings = check(schema, it.case, TODAY)
    if schema.get("official_pdf_fields"):
        from axle_forms.fill import fill_official
        pdf = fill_official(schema, it.case, str(pathlib.Path(__file__).parent / "official" / (form_id.lower() + ".pdf")))
        name_suffix = "OFFICIAL-DRAFT"
    else:
        pdf = fill_pdf(make_demo_pdf(schema), schema, it.case); name_suffix = "DEMO-DRAFT"
    name = f"{form_id.lower()}-{lang}"
    (OUT / f"{name}-{name_suffix}.pdf").write_bytes(pdf)
    return log, findings, checklist(schema, it.case), untraced_fields(it.case), read_back(pdf)

if __name__ == "__main__":
    report = []
    for (form, lang), replies in SCRIPTS.items():
        log, findings, cl, untraced, rb = run(form, lang, replies)
        report.append({"form": form, "lang": lang, "conversation": log,
                       "findings": [f.__dict__ for f in findings], "checklist": cl,
                       "untraced_values": untraced, "pdf_fields_written": {k: v for k, v in rb.items() if v and "BarCode" not in k}})
    (OUT / "demo-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, default=str))
    for r in report:
        print(f"== {r['form']} ({r['lang']}) ==")
        for q, a in r["conversation"][:3]:
            print("  Q:", q, "| A:", a)
        print("  findings:", [(f['severity'], f['code'], f['field_id']) for f in r["findings"]])
        print("  checklist:", r["checklist"])
        print("  untraced:", r["untraced_values"], "| fields written:", len(r["pdf_fields_written"]))
