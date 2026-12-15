"""PDF population. Official PDFs could not be retrieved in this environment, so the demo
fills a locally generated DEMO layout (clearly marked). The mapping layer works with any
AcroForm PDF: set schema['official_pdf_fields'] = {field_id: pdf_field_name} and call fill_pdf."""
import io
from datetime import date
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

BANNER = "DEMO LAYOUT - NOT AN OFFICIAL USCIS FORM - DRAFT FOR USER REVIEW - NOT SIGNED OR SUBMITTED"

def make_demo_pdf(schema) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    w, h = letter
    c.setFont("Helvetica-Bold", 9); c.drawString(36, h - 30, BANNER)
    c.setFont("Helvetica-Bold", 14); c.drawString(36, h - 55, f"{schema['form_id']} (demo layout)")
    y = h - 90
    for f in schema["fields"]:
        if y < 60:
            c.showPage(); y = h - 60
        c.setFont("Helvetica", 9); c.drawString(36, y + 14, f["label"])
        c.acroForm.textfield(name=f["id"], x=36, y=y - 6, width=360, height=18, borderStyle="inset", forceBorder=True, fieldFlags="")
        y -= 40
    c.save()
    return buf.getvalue()

def fmt(v):
    return v.strftime("%m/%d/%Y") if isinstance(v, date) else str(v)

def fill_official(schema, case, pdf_path):
    return fill_pdf(open(pdf_path, "rb").read(), schema, case)

def fill_pdf(pdf_bytes, schema, case, mapping=None) -> bytes:
    """mapping: field_id -> PDF field name (defaults to the same ids). Only values that
    have provenance in the case are written; absent fields stay blank."""
    r = PdfReader(io.BytesIO(pdf_bytes))
    names = set((r.get_fields() or {}).keys())
    official = schema.get("official_pdf_fields")
    mapping = mapping or official or {f["id"]: f["id"] for f in schema["fields"] if not f.get("no_pdf")}
    banned = set(schema.get("never_filled", []))
    if banned & set(mapping.values()):
        raise ValueError("refusing to fill signature fields")
    missing = [n for n in mapping.values() if n not in names]
    if missing:
        raise ValueError(f"mapping names not in PDF: {missing}")
    wr = PdfWriter()
    wr.append(r)
    af = wr._root_object.get("/AcroForm")
    af = af.get_object() if af is not None else None
    if af is not None:
        if "/XFA" in af: del af["/XFA"]      # make viewers use the AcroForm values, not the XFA copy
        from pypdf.generic import NameObject, BooleanObject
        af[NameObject("/NeedAppearances")] = BooleanObject(True)
    values = {}
    for fid, pdfname in mapping.items():
        ents = case.values(fid)
        if ents:
            values[pdfname] = fmt(ents[-1].value)
    for page in wr.pages:
        wr.update_page_form_field_values(page, values, auto_regenerate=False)
    _set_checkboxes(wr, schema, case)
    out = io.BytesIO(); wr.write(out)
    return out.getvalue()

def _full_name(annot):
    parts = []
    node = annot
    while node is not None:
        t = node.get("/T")
        if t is not None:
            parts.append(str(t))
        par = node.get("/Parent")
        node = par.get_object() if par is not None else None
    return ".".join(reversed(parts))

def _set_checkboxes(wr, schema, case):
    """Tick the box that matches the user's stated choice; never tick on a guess."""
    from pypdf.generic import NameObject
    boxes = schema.get("official_pdf_checkboxes") or {}
    want = {}
    for fid, choices in boxes.items():
        ents = case.values(fid)
        if ents and ents[-1].value in choices:
            want[choices[ents[-1].value]] = True
    if not want:
        return
    for page in wr.pages:
        for a in page.get("/Annots", []):
            a = a.get_object()
            name = _full_name(a)
            if name in want:
                on = [k for k in a["/AP"]["/N"].keys() if k != "/Off"][0]
                a[NameObject("/V")] = NameObject(on)
                a[NameObject("/AS")] = NameObject(on)

def read_back(pdf_bytes):
    r = PdfReader(io.BytesIO(pdf_bytes))
    return {k: (v.get("/V") or "") for k, v in (r.get_fields() or {}).items()}
