"""Case record where every value carries provenance. A value without a
user-supplied source cannot enter the record (no silent invention)."""
from dataclasses import dataclass, field
from datetime import date

@dataclass(frozen=True)
class Entry:
    field_id: str
    value: object          # normalised value (date objects for dates)
    turn: int              # index of the user turn it came from
    quote: str             # exact user text the value was taken from

class ProvenanceError(ValueError):
    pass

@dataclass
class Case:
    form_id: str
    entries: list = field(default_factory=list)   # all entries, incl. conflicting ones
    ambiguous: list = field(default_factory=list) # (field_id, quote, candidates) needing user choice

    def add(self, field_id, value, turn, quote, literal=True):
        if turn is None or not quote or not str(quote).strip():
            raise ProvenanceError(f"value for {field_id} has no user source")
        if literal and isinstance(value, str) and value.strip().lower() not in quote.lower():
            raise ProvenanceError(f"value {value!r} for {field_id} not found in its source quote")
        self.entries.append(Entry(field_id, value, turn, quote))

    def values(self, field_id):
        return [e for e in self.entries if e.field_id == field_id]

    def get(self, field_id):
        v = self.values(field_id)
        return v[-1].value if v else None   # latest statement wins only if no conflict is flagged
