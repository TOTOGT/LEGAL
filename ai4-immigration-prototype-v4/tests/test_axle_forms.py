import random, pytest
from datetime import date, timedelta
from axle_forms.case import Case, ProvenanceError
from axle_forms.extract import find_dates, MONTHS
from axle_forms.intake import Intake
from axle_forms.schema import load_schema, field_ids
from axle_forms.verify import check, checklist, untraced_fields
from axle_forms.fill import make_demo_pdf, fill_pdf, read_back, fmt

TODAY = date(2026, 11, 25)
FORMS = ["AR-11", "I-751", "I-829"]

def codes(fs): return {f.code for f in fs}

# ---- schema sanity
@pytest.mark.parametrize("form", FORMS)
def test_schema_is_consistent(form):
    s = load_schema(form); ids = set(field_ids(s))
    assert len(ids) == len(s["fields"]), "duplicate field ids"
    if s["edition"] is None: assert "DRAFT" in s["schema_status"]
    else: assert "official" in s["schema_status"].lower() and s["official_pdf_fields"]
    for f in s["fields"]:
        if f["type"] == "enum": assert f["options"]
        if "required_if" in f: assert f["required_if"]["field"] in ids
    for c in s["checklist"]: assert c["when"]["field"] in ids
    for r in s["date_rules"]: assert r["from"] in ids

# ---- provenance / no invention
def test_value_without_source_is_rejected():
    c = Case("AR-11")
    with pytest.raises(ProvenanceError): c.add("family_name", "Rivera", None, "Rivera")
    with pytest.raises(ProvenanceError): c.add("family_name", "Rivera", 1, "")
    with pytest.raises(ProvenanceError): c.add("family_name", "Rivera", 1, "my name is Perez")

@pytest.mark.parametrize("form,lang", [(f, l) for f in FORMS for l in ("en", "es", "pt")])
def test_fuzzed_replies_never_create_untraced_values(form, lang):
    rnd = random.Random(7)
    junk = ["", "  ", "maybe", "??", "12/13/2020", "A12", "00000", "ZZ", "2025-02-30", "sí", "no", "lost", "Newark NJ 07102", "A123456789"]
    it = Intake(form, lang)
    for _ in range(60):
        if it.question() is None: break
        it.answer(rnd.choice(junk))
    assert untraced_fields(it.case) == []
    for e in it.case.entries:
        assert e.quote.strip()

# ---- dates
def test_ambiguous_slash_date_is_not_guessed():
    d, span, cands = find_dates("I moved on 03/04/2025")[0]
    assert d is None and cands == [date(2025, 3, 4), date(2025, 4, 3)]

def test_unambiguous_slash_and_invalid():
    assert find_dates("25/12/2024")[0][0] == date(2024, 12, 25)
    assert find_dates("31/02/2025")[0][0] is None and find_dates("31/02/2025")[0][2] == []
    assert find_dates("04/04/2025")[0][0] == date(2025, 4, 4)

def test_all_months_parse_identically_in_three_languages():
    en = {1:"January",2:"February",3:"March",4:"April",5:"May",6:"June",7:"July",8:"August",9:"September",10:"October",11:"November",12:"December"}
    es = {1:"enero",2:"febrero",3:"marzo",4:"abril",5:"mayo",6:"junio",7:"julio",8:"agosto",9:"septiembre",10:"octubre",11:"noviembre",12:"diciembre"}
    pt = {1:"janeiro",2:"fevereiro",3:"março",4:"abril",5:"maio",6:"junho",7:"julho",8:"agosto",9:"setembro",10:"outubro",11:"novembro",12:"dezembro"}
    for m in range(1, 13):
        want = date(2021, m, 9)
        assert find_dates(f"{en[m]} 9, 2021")[0][0] == want
        assert find_dates(f"9 de {es[m]} de 2021")[0][0] == want
        assert find_dates(f"9 de {pt[m]} de 2021")[0][0] == want

def test_ambiguous_date_blocks_until_resolved():
    it = Intake("AR-11", "en")
    for r in ["Rivera", "Dana"]: it.question(); it.answer(r)
    it.question(); it.skip()   # middle name
    it.question(); it.skip()   # A-number
    it.question(); err = it.answer("03/04/1990")
    assert err is not None and it.case.values("dob") == []
    assert "AMBIGUOUS_DATE" in codes(check(it.schema, it.case, TODAY))
    it.question(); assert it.answer("4 March 1990") is None
    assert it.case.get("dob") == date(1990, 3, 4)
    assert "AMBIGUOUS_DATE" not in codes(check(it.schema, it.case, TODAY))

def test_date_arithmetic_matches_python_for_random_dates():
    rnd = random.Random(1); s = load_schema("AR-11")
    for _ in range(300):
        moved = date(2020, 1, 1) + timedelta(days=rnd.randint(0, 2500))
        c = Case("AR-11"); c.add("date_moved", moved, 1, moved.isoformat(), literal=False)
        info = [f for f in check(s, c, TODAY) if f.code == "NOTIFY_WINDOW"][0]
        d = moved + timedelta(days=10)
        assert str(d) in info.message and f"{(d - TODAY).days} days from today" in info.message

def test_i751_window_opens_90_days_before_expiry():
    s = load_schema("I-751"); c = Case("I-751")
    c.add("cr_expires", date(2027, 1, 15), 1, "2027-01-15", literal=False)
    msg = [f for f in check(s, c, TODAY) if f.code == "WINDOW_OPENS_JOINT"][0].message
    assert "2026-10-17" in msg                      # 2027-01-15 minus 90 days, computed independently
    assert date(2027, 1, 15) - timedelta(days=90) == date(2026, 10, 17)

def test_i829_window_is_90_days_before_second_anniversary():
    s = load_schema("I-829"); c = Case("I-829")
    c.add("date_conditional_admission", date(2025, 3, 3), 1, "2025-03-03", literal=False)
    msg = [f for f in check(s, c, TODAY) if f.code == "WINDOW_OPENS"][0].message
    assert "anniversary 2027-03-03" in msg and "starts 2026-12-03" in msg
    c2 = Case("I-829"); c2.add("date_conditional_admission", date(2024, 2, 29), 1, "2024-02-29", literal=False)
    assert "Feb 29" in [f for f in check(s, c2, TODAY) if f.code == "WINDOW_OPENS"][0].message

def test_i829_admission_date_sanity():
    s = load_schema("I-829"); c = Case("I-829")
    c.add("date_conditional_admission", date(2027, 1, 1), 1, "2027-01-01", literal=False)
    assert "ADMISSION_IN_FUTURE" in codes(check(s, c, TODAY))

def test_impossible_date_combinations():
    s = load_schema("AR-11"); c = Case("AR-11")
    c.add("dob", date(2000, 1, 1), 1, "2000-01-01", literal=False)
    c.add("date_moved", date(1999, 1, 1), 2, "1999-01-01", literal=False)
    assert "MOVE_BEFORE_BIRTH" in codes(check(s, c, TODAY))
    c2 = Case("AR-11"); c2.add("dob", date(2030, 1, 1), 1, "2030-01-01", literal=False)
    assert "DOB_FUTURE" in codes(check(s, c2, TODAY))

# ---- completeness, conditionals, contradictions
def test_missing_and_conditional_sections():
    s = {"form_id": "T", "fields": [
        {"id": "reason", "label": "reason", "type": "enum", "required": True, "options": ["a", "b"]},
        {"id": "extra", "label": "extra", "type": "text", "required": False, "required_if": {"field": "reason", "equals": "b"}}],
        "date_rules": [], "checklist": [{"item": "doc", "when": {"field": "reason", "equals": "b"}, "status": "x"}]}
    c = Case("T")
    assert {f.field_id for f in check(s, c, TODAY) if f.code == "MISSING"} == {"reason"}
    c.add("reason", "a", 1, "a", literal=False)
    assert "extra" not in {f.field_id for f in check(s, c, TODAY) if f.code == "MISSING"} and checklist(s, c) == []
    c.add("reason", "b", 2, "b", literal=False)
    assert "extra" in {f.field_id for f in check(s, c, TODAY) if f.code == "MISSING"} and len(checklist(s, c)) == 1

def test_contradiction_detected():
    s = load_schema("AR-11"); c = Case("AR-11")
    c.add("dob", date(1990, 4, 12), 1, "1990-04-12", literal=False)
    c.add("dob", date(1991, 4, 12), 5, "1991-04-12", literal=False)
    assert "CONFLICT" in codes(check(s, c, TODAY))

def test_invalid_field_formats():
    s = load_schema("AR-11"); c = Case("AR-11")
    c.add("a_number", "123", 1, "A123"); c.add("new_zip", "0710", 2, "0710"); c.add("new_state", "XX", 3, "XX", literal=False)
    bad = {f.field_id for f in check(s, c, TODAY) if f.code == "INVALID"}
    assert {"a_number", "new_zip", "new_state"} <= bad

def test_required_field_cannot_be_skipped():
    it = Intake("I-751", "en"); it.question()
    assert it.skip() is False

# ---- end to end and PDF
SCRIPT = ["Rivera", "Dana", "skip", "skip", "1990-04-12", "12 Elm Street", "apartment", "4B", "Newark", "NJ", "07102", "98 Oak Avenue", "skip", "Trenton", "NJ", "08608", "skip", "skip", "skip", "skip", "skip", "November 10, 2026"]
def _run_ar11():
    it = Intake("AR-11", "en")
    for r in SCRIPT:
        if it.question() is None: break
        it.skip() if r == "skip" else it.answer(r)
    return it

def test_end_to_end_clean_case_has_no_errors():
    it = _run_ar11()
    assert [f for f in check(it.schema, it.case, TODAY) if f.severity == "error"] == []

def test_pdf_contains_only_traced_values_and_leaves_others_blank():
    it = _run_ar11()
    ids = {f["id"]: f["id"] for f in it.schema["fields"] if not f.get("no_pdf")}
    out = read_back(fill_pdf(make_demo_pdf(it.schema), it.schema, it.case, mapping=ids))
    for fid, v in out.items():
        if fid == "date_moved": continue
        ents = it.case.values(fid)
        assert (v == "") == (not ents), fid
        if ents: assert v == fmt(ents[-1].value)
    assert out["date_moved"] == ""        # not on the real form: never written to a PDF
    assert out["a_number"] == ""          # skipped, so blank and not invented
    assert out["dob"] == "04/12/1990"

def test_pdf_mapping_with_unknown_field_is_refused():
    it = _run_ar11(); pdf = make_demo_pdf(it.schema)
    with pytest.raises(ValueError): fill_pdf(pdf, it.schema, it.case, mapping={"family_name": "NoSuchField"})

def test_no_signature_or_submission_functions_exist():
    import axle_forms.fill as f, axle_forms.intake as i
    names = " ".join(dir(f) + dir(i)).lower()
    assert "sign" not in names.replace("signature", "") and "submit" not in names


# ---- official AR-11 (edition 11/02/22) ----
import pathlib
OFFICIAL = pathlib.Path(__file__).resolve().parent.parent / "official" / "ar-11.pdf"
PFX = "form1[0].#subform[0]."

def test_official_mapping_names_exist_in_official_pdf():
    from pypdf import PdfReader
    s = load_schema("AR-11")
    names = set(PdfReader(str(OFFICIAL)).get_fields().keys())
    assert s["edition"] == "11/02/22"
    assert set(s["official_pdf_fields"].values()) <= names
    assert set(s["official_pdf_fields"]) <= set(field_ids(s))

def test_official_fill_values_blank_fields_and_unsigned():
    from axle_forms.fill import fill_official
    it = _run_ar11()
    out = read_back(fill_official(it.schema, it.case, str(OFFICIAL)))
    m = it.schema["official_pdf_fields"]
    assert out[m["family_name"]] == "Rivera" and out[m["dob"]] == "04/12/1990"
    assert out[m["new_city"]] == "Newark" and out[m["old_city"]] == "Trenton"
    assert out[PFX + "S3_SignatureApplicant[0]"] == "" and out[PFX + "S3_DateofSignature[0]"] == ""
    assert out[m["a_number"]] == "" and out[m["middle_name"]] == ""
    written = {k for k, v in out.items() if v}
    expected = {m[e.field_id] for e in it.case.entries if e.field_id in m}
    expected.add(it.schema["official_pdf_checkboxes"]["new_unit_type"]["apt"])   # the one box the user chose
    assert written == expected

def test_signature_fields_cannot_be_mapped():
    s = load_schema("AR-11"); it = _run_ar11()
    with pytest.raises(ValueError):
        fill_pdf(OFFICIAL.read_bytes(), s, it.case, mapping={"family_name": PFX + "S3_SignatureApplicant[0]"})

def test_previous_address_is_optional_per_official_form():
    s = load_schema("AR-11"); c = Case("AR-11")
    missing = {f.field_id for f in check(s, c, TODAY) if f.code == "MISSING"}
    assert {"new_street", "new_city", "new_state", "new_zip", "family_name", "given_name", "dob"} <= missing
    assert not ({"old_street", "old_city", "old_state", "old_zip", "date_moved"} & missing)


# ---- official I-751 and I-829 (subsets) ----
@pytest.mark.parametrize("form,pdf,edition", [("I-751", "i-751.pdf", "04/01/24"), ("I-829", "i-829.pdf", "01/20/25")])
def test_official_subset_mapping_exists_and_fill_is_traced(form, pdf, edition):
    from pypdf import PdfReader
    from axle_forms.fill import fill_official
    path = OFFICIAL.parent / pdf
    s = load_schema(form)
    base = {k: v for k, v in PdfReader(str(path)).get_fields().items()}
    assert s["edition"] == edition and set(s["official_pdf_fields"].values()) <= set(base)
    before = read_back(path.read_bytes())
    # synthetic full case, values quoted from synthetic user text
    c = Case(form); t = 0
    samples = {"text": "Synthetic", "anumber": "123456789", "date": date(1990, 5, 5), "state": "NJ", "zip": "07102"}
    for f in s["fields"]:
        t += 1; v = samples[f["type"]]
        c.add(f["id"], v, t, str(v), literal=False)
    after = read_back(fill_official(s, c, str(path)))
    changed = {k for k in after if after[k] != before.get(k, "")}
    assert changed == set(s["official_pdf_fields"].values())

@pytest.mark.parametrize("form", ["I-751", "I-829"])
def test_sensitive_and_unmodelled_fields_stay_blank(form):
    s = load_schema(form)
    mapped = " ".join(s["official_pdf_fields"].values()).lower()
    assert "ssn" not in mapped and "signature" not in mapped


def test_ar11_unit_checkbox_and_number_filled_and_nothing_else_ticked():
    from pypdf import PdfReader
    from axle_forms.fill import fill_official, _full_name
    it = _run_ar11()
    pdf = fill_official(it.schema, it.case, str(OFFICIAL))
    import io
    r = PdfReader(io.BytesIO(pdf)); ticked = set()
    for pg in r.pages:
        for a in pg.get("/Annots", []):
            a = a.get_object()
            if "Unit" in _full_name(a) and str(a.get("/AS", "/Off")) != "/Off":
                ticked.add(_full_name(a))
    boxes = it.schema["official_pdf_checkboxes"]
    assert ticked == {boxes["new_unit_type"]["apt"]}
    out = read_back(pdf); m = it.schema["official_pdf_fields"]
    assert out[m["new_unit_number"]] == "4B" and out[m["old_unit_number"]] == ""

def test_unit_number_requires_type_and_vice_versa():
    s = load_schema("AR-11"); c = Case("AR-11")
    c.add("new_unit_type", "apt", 1, "apartment", literal=False)
    assert "new_unit_number" in {f.field_id for f in check(s, c, TODAY) if f.code == "MISSING"}
    c2 = Case("AR-11"); c2.add("old_unit_number", "4B", 1, "4B")
    assert "UNIT_TYPE_MISSING" in codes(check(s, c2, TODAY))

def test_every_printed_nonsignature_text_field_is_mapped():
    from pypdf import PdfReader
    s = load_schema("AR-11")
    names = PdfReader(str(OFFICIAL)).get_fields()
    text = {k for k, v in names.items() if v.get("/FT") in ("/Tx", "/Ch")}
    mapped = set(s["official_pdf_fields"].values()) | set(s["never_filled"])
    assert text <= mapped, text - mapped
    boxes = {k for k, v in names.items() if v.get("/FT") == "/Btn" and "Unit" in k}
    assert boxes == {b for d in s["official_pdf_checkboxes"].values() for b in d.values()}
