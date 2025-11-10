import re
from datetime import datetime

def validate_name_cyrillic(name: str, field: str) -> str:
    if not name:
        raise ValueError(f"{field} est requis")
    pattern = r"^[А-ЯЁ][а-яё\-]{1,}$"
    if not re.match(pattern, name):
        raise ValueError(f"{field} must be in Cyrillic and begin with a capital letter")
    return name

def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 11 and digits.startswith("7"):
        return f"+7({digits[1:4]}){digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
    raise ValueError("Invalid phone number (+7(XXX)XXX-XX-XX)")

def normalize_email(email: str) -> str:
    email = email.strip().lower()
    pattern = r"^[a-z0-9._%+-]{3,}@[a-z0-9.-]{3,}\.[a-z]{2,}$"
    if not re.match(pattern, email):
        raise ValueError("Adresse e-mail invalid")
    return email

def serialize_person(person) -> dict:
    return {
        "id": person.id,
        "last_name": person.last_name,
        "first_name": person.first_name,
        "middle_name": person.middle_name,
        "birth_date": person.birth_date,
        "gender": person.gender,
        "addresses": [{"id": a.id, "value": a.value} for a in person.addresses],
        "phones": [{"id": p.id, "value": p.value} for p in person.phones],
        "emails": [{"id": e.id, "value": e.value} for e in person.emails],
    }
