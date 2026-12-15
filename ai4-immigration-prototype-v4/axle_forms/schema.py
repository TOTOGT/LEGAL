import json, pathlib
SCHEMA_DIR = pathlib.Path(__file__).resolve().parent.parent / "schemas"

def load_schema(form_id: str) -> dict:
    name = form_id.lower().replace("-", "") + ".json"
    return json.loads((SCHEMA_DIR / name).read_text())

def field_ids(schema):
    return [f["id"] for f in schema["fields"]]

def field(schema, fid):
    for f in schema["fields"]:
        if f["id"] == fid:
            return f
    raise KeyError(fid)
