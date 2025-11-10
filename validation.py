import re
from datetime import datetime
from typing import List, Dict, Any
from pydantic import BaseModel

class ValidationError(BaseModel):
    field: str
    error: str

class ValidationResult(BaseModel):
    is_valid: bool
    errors: List[ValidationError]

def validate_person_data(data: Dict[str, Any]) -> ValidationResult:
    errors = []
    
    # Validation du nom de famille
    last_name = data.get('last_name', '')
    if not last_name or len(last_name) < 2:
        errors.append(ValidationError(field='last_name', error='Фамилия обязательна, минимум 2 символа'))
    elif not re.match(r'^[А-ЯЁ][а-яёА-ЯЁ\-]*$', last_name):
        errors.append(ValidationError(field='last_name', error='Фамилия должна начинаться с заглавной буквы и содержать только кириллицу и дефис'))
    
    # Validation du prénom
    first_name = data.get('first_name', '')
    if not first_name or len(first_name) < 2:
        errors.append(ValidationError(field='first_name', error='Имя обязательно, минимум 2 символа'))
    elif not re.match(r'^[А-ЯЁ][а-яёА-ЯЁ\-]*$', first_name):
        errors.append(ValidationError(field='first_name', error='Имя должно начинаться с заглавной буквы и содержать только кириллицу и дефис'))
    
    # Validation du patronyme
    middle_name = data.get('middle_name', '')
    if middle_name and len(middle_name) > 0:
        if len(middle_name) < 2:
            errors.append(ValidationError(field='middle_name', error='Отчество должно содержать минимум 2 символа'))
        elif not re.match(r'^[А-ЯЁ][а-яёА-ЯЁ\-]*$', middle_name):
            errors.append(ValidationError(field='middle_name', error='Отчество должно начинаться с заглавной буквы и содержать только кириллицу и дефис'))
    
    # Validation de la date de naissance
    birth_date = data.get('birth_date', '')
    try:
        datetime.strptime(birth_date, "%m.%d.%Y")
    except ValueError:
        errors.append(ValidationError(field='birth_date', error='Дата рождения должна быть в формате MM.DD.YYYY'))
    
    # Validation du genre
    gender = data.get('gender', '')
    if gender not in ['М', 'Ж']:
        errors.append(ValidationError(field='gender', error='Пол должен быть "М" или "Ж"'))
    
    # Validation des adresses
    for i, address in enumerate(data.get('addresses', [])):
        address_value = address.get('value', '') if isinstance(address, dict) else address.value
        if not address_value or not address_value.strip():
            errors.append(ValidationError(field=f'addresses[{i}]', error='Адрес не может быть пустым'))
    
    # Validation des téléphones
    for i, phone in enumerate(data.get('phones', [])):
        phone_value = phone.get('value', '') if isinstance(phone, dict) else phone.value
        if phone_value and not re.match(r'^\+7\(\d{3}\)\d{3}-\d{2}-\d{2}$', phone_value):
            errors.append(ValidationError(field=f'phones[{i}]', error='Номер телефона должен быть в формате +7(XXX)XXX-XX-XX'))
    
    # Validation des emails
    for i, email in enumerate(data.get('emails', [])):
        email_value = email.get('value', '') if isinstance(email, dict) else email.value
        if email_value:
            if not re.match(r'^[A-Za-z0-9._%+-]{3,}@[A-Za-z0-9.-]{2,}\.[A-Za-z]{2,}$', email_value):
                errors.append(ValidationError(field=f'emails[{i}]', error='Адрес электронной почты должен быть в формате login@domain'))
    
    return ValidationResult(is_valid=len(errors) == 0, errors=errors)