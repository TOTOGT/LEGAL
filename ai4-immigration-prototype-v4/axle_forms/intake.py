"""Conversational data collection for the demo: asks for the next missing field in
the user's language, parses the reply by field type, and records provenance.
Translations are machine-drafted placeholders and need review by native speakers."""
import re
from .case import Case
from .extract import find_dates, find_anumbers, find_zips
from .schema import load_schema, field
from .verify import is_required, STATES

ASK = {"en": "Please tell me: {label}", "es": "Por favor indique: {label}", "pt": "Por favor informe: {label}"}
AGAIN = {"en": "I could not read that. {hint}", "es": "No pude leer eso. {hint}", "pt": "Não consegui ler isso. {hint}"}
HINT = {
 "date": {"en": "Please give a full date such as 2025-03-14 or March 14, 2025.",
          "es": "Indique una fecha completa, por ejemplo 14 de marzo de 2025.",
          "pt": "Informe uma data completa, por exemplo 14 de março de 2025."},
 "anumber": {"en": "An A-Number has 7 to 9 digits.", "es": "El número A tiene de 7 a 9 dígitos.", "pt": "O número A tem de 7 a 9 dígitos."},
 "zip": {"en": "A ZIP code has 5 digits.", "es": "El código postal tiene 5 dígitos.", "pt": "O CEP americano tem 5 dígitos."},
 "state": {"en": "Use the two-letter state code, e.g. NJ.", "es": "Use el código de dos letras del estado, p. ej. NJ.", "pt": "Use o código de duas letras do estado, ex.: NJ."},
 "yesno": {"en": "Answer yes or no.", "es": "Responda sí o no.", "pt": "Responda sim ou não."},
 "enum": {"en": "Choose one of the listed options.", "es": "Elija una de las opciones.", "pt": "Escolha uma das opções."},
 "text": {"en": "Please type your answer.", "es": "Escriba su respuesta.", "pt": "Digite sua resposta."},
}
LABELS = {
 "old_unit_type": {"es": "dirección anterior: tipo de unidad (apartamento, suite o piso), si aplica", "pt": "endereço anterior: tipo de unidade (apartamento, suíte ou andar), se houver"},
 "new_unit_type": {"es": "dirección actual: tipo de unidad (apartamento, suite o piso), si aplica", "pt": "endereço atual: tipo de unidade (apartamento, suíte ou andar), se houver"},
 "mail_unit_type": {"es": "dirección postal: tipo de unidad (apartamento, suite o piso), si aplica", "pt": "endereço postal: tipo de unidade (apartamento, suíte ou andar), se houver"},
 "old_unit_number": {"es": "dirección anterior: número de unidad", "pt": "endereço anterior: número da unidade"},
 "new_unit_number": {"es": "dirección actual: número de unidad", "pt": "endereço atual: número da unidade"},
 "mail_unit_number": {"es": "dirección postal: número de unidad", "pt": "endereço postal: número da unidade"},
 "middle_name": {"es": "segundo nombre (si tiene)", "pt": "nome do meio (se tiver)"},
 "country_of_citizenship": {"es": "país de ciudadanía o nacionalidad", "pt": "país de cidadania ou nacionalidade"},
 "date_of_marriage": {"es": "fecha del matrimonio", "pt": "data do casamento"},
 "place_of_marriage": {"es": "lugar del matrimonio", "pt": "local do casamento"},
 "cr_expires": {"es": "fecha en que vence su residencia condicional", "pt": "data em que vence sua residência condicional"},
 "phys_street": {"es": "dirección física: calle y número", "pt": "endereço físico: rua e número"},
 "phys_city": {"es": "dirección física: ciudad", "pt": "endereço físico: cidade"},
 "phys_state": {"es": "dirección física: estado", "pt": "endereço físico: estado"},
 "phys_zip": {"es": "dirección física: código postal", "pt": "endereço físico: CEP"},
 "date_conditional_admission": {"es": "fecha de admisión como residente permanente condicional", "pt": "data de admissão como residente permanente condicional"},
 "mail_street": {"es": "dirección postal en EE. UU.: calle y número", "pt": "endereço postal nos EUA: rua e número"},
 "mail_city": {"es": "dirección postal en EE. UU.: ciudad", "pt": "endereço postal nos EUA: cidade"},
 "mail_state": {"es": "dirección postal en EE. UU.: estado", "pt": "endereço postal nos EUA: estado"},
 "mail_zip": {"es": "dirección postal en EE. UU.: código postal", "pt": "endereço postal nos EUA: CEP"},
 "family_name": {"es": "apellido", "pt": "sobrenome"},
 "given_name": {"es": "nombre", "pt": "nome"},
 "a_number": {"es": "número A (si tiene)", "pt": "número A (se tiver)"},
 "dob": {"es": "fecha de nacimiento", "pt": "data de nascimento"},
 "date_moved": {"es": "fecha en que se mudó", "pt": "data da mudança"},
 "country_of_birth": {"es": "país de nacimiento", "pt": "país de nascimento"},
 "old_street": {"es": "dirección anterior: calle", "pt": "endereço anterior: rua"},
 "old_city": {"es": "dirección anterior: ciudad", "pt": "endereço anterior: cidade"},
 "old_state": {"es": "dirección anterior: estado", "pt": "endereço anterior: estado"},
 "old_zip": {"es": "dirección anterior: código postal", "pt": "endereço anterior: CEP"},
 "new_street": {"es": "dirección nueva: calle", "pt": "endereço novo: rua"},
 "new_city": {"es": "dirección nueva: ciudad", "pt": "endereço novo: cidade"},
 "new_state": {"es": "dirección nueva: estado", "pt": "endereço novo: estado"},
 "new_zip": {"es": "dirección nueva: código postal", "pt": "endereço novo: CEP"},
 "reason": {"es": "motivo (perdida/robo, dañada, vence, cambio de nombre, nunca recibida)", "pt": "motivo (perdido/roubado, danificado, vencendo, mudança de nome, nunca recebido)"},
 "card_expiry": {"es": "fecha de vencimiento de la tarjeta", "pt": "data de validade do cartão"},
 "mailing_street": {"es": "dirección postal: calle", "pt": "endereço postal: rua"},
 "mailing_city": {"es": "dirección postal: ciudad", "pt": "endereço postal: cidade"},
 "mailing_state": {"es": "dirección postal: estado", "pt": "endereço postal: estado"},
 "mailing_zip": {"es": "dirección postal: código postal", "pt": "endereço postal: CEP"},
 "physical_same": {"es": "¿la dirección física es igual a la postal?", "pt": "o endereço físico é igual ao postal?"},
 "physical_street": {"es": "dirección física: calle", "pt": "endereço físico: rua"},
}
YES = {"yes", "y", "sí", "si", "sim", "yeah"}
NO = {"no", "n", "não", "nao", "nope"}
ENUM_WORDS = {
 "lost_stolen": ["lost", "stolen", "perdi", "perdid", "robad", "roubad", "extravi"],
 "damaged": ["damag", "dañad", "danificad", "broken"],
 "apt": ["apartment", "apartamento", "apto"],
 "ste": ["suite", "sala"],
 "flr": ["floor", "piso", "andar"],
 "expiring_or_expired": ["expir", "vence", "venci", "renew", "renov", "validade"],
 "name_change": ["name change", "cambio de nombre", "mudança de nome", "mudanca de nome"],
 "never_received": ["never received", "nunca recib", "nunca receb"],
}

class Intake:
    def __init__(self, form_id, lang="en"):
        self.schema = load_schema(form_id)
        self.lang = lang if lang in ASK else "en"
        self.case = Case(form_id)
        self.turn = 0
        self.current = None
        self.skipped = set()

    def _label(self, f):
        return LABELS.get(f["id"], {}).get(self.lang, f["label"])

    def next_field(self):
        for f in self.schema["fields"]:
            if f["id"] in self.skipped:
                continue
            if self.case.values(f["id"]) and not any(i == f["id"] for i, _, _ in self.case.ambiguous):
                continue
            if is_required(f, self.case) or (not f.get("required") and not f.get("required_if") and f["id"] not in self.skipped):
                return f
        return None

    def question(self):
        f = self.next_field()
        self.current = f
        if f is None:
            return None
        q = ASK[self.lang].format(label=self._label(f))
        if f["type"] == "enum":
            q += " [" + ", ".join(f["options"]) + "]"
        return q

    def skip(self):
        """User declines an optional field; only optional fields may be skipped."""
        if self.current and not is_required(self.current, self.case):
            self.skipped.add(self.current["id"])
            return True
        return False

    def answer(self, text):
        f = self.current
        t = self.turn = self.turn + 1
        if f is None:
            return None
        fid, typ = f["id"], f["type"]
        ok = False
        if typ == "date":
            found = find_dates(text)
            if found:
                d, span, cands = found[0]
                self.case.ambiguous = [a for a in self.case.ambiguous if a[0] != fid]
                if d:
                    self.case.add(fid, d, t, span, literal=False); ok = True
                else:
                    self.case.ambiguous.append((fid, span, cands))
        elif typ == "anumber":
            found = find_anumbers(text)
            if found:
                self.case.add(fid, found[0][0], t, found[0][1]); ok = True
            elif re.fullmatch(r"\s*\d{7,9}\s*", text):
                self.case.add(fid, text.strip(), t, text.strip()); ok = True
        elif typ == "zip":
            z = find_zips(text)
            if z:
                self.case.add(fid, z[0], t, text.strip()); ok = True
        elif typ == "state":
            for tok in re.findall(r"\b[A-Za-z]{2}\b", text):
                if tok.upper() in STATES:
                    self.case.add(fid, tok.upper(), t, text.strip(), literal=False); ok = True; break
        elif typ == "yesno":
            w = text.strip().lower().rstrip(".!")
            if w in YES:
                self.case.add(fid, "yes", t, text.strip(), literal=False); ok = True
            elif w in NO:
                self.case.add(fid, "no", t, text.strip(), literal=False); ok = True
        elif typ == "enum":
            low = text.lower()
            for opt in f["options"]:
                if opt in low or any(k in low for k in ENUM_WORDS.get(opt, [])):
                    self.case.add(fid, opt, t, text.strip(), literal=False); ok = True; break
        else:
            if text.strip():
                self.case.add(fid, text.strip(), t, text.strip()); ok = True
        if ok:
            return None
        return AGAIN[self.lang].format(hint=HINT[typ][self.lang])
