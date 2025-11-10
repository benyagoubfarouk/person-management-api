from datetime import date, datetime
from pydantic import BaseModel, field_validator, model_validator
from typing import List, Optional, Dict, Any
import re

class AddressCreate(BaseModel):
    value: str

class PhoneCreate(BaseModel):
    value: str

class EmailCreate(BaseModel):
    value: str

class PersonCreate(BaseModel):
    last_name: str
    first_name: str
    middle_name: Optional[str] = None
    birth_date: str  # Format MM.DD.YYYY
    gender: str
    addresses: List[AddressCreate] = []
    phones: List[PhoneCreate] = []
    emails: List[EmailCreate] = []

    @field_validator('last_name')
    @classmethod
    def validate_last_name(cls, v):
        if not v or len(v) < 2:
            raise ValueError('Family registered, minimum 2 symbols')
        if not re.match(r'^[А-ЯЁ][а-яёА-ЯЁ\-]*$', v):
            raise ValueError('Фамилия должна начинаться с заглавной буквы и содержать только кириллицу ')
        return v

    @field_validator('first_name')
    @classmethod
    def validate_first_name(cls, v):
        if not v or len(v) < 2:
            raise ValueError('Name is required, minimum 2 characters')
        if not re.match(r'^[А-ЯЁ][а-яёА-ЯЁ\-]*$', v):
            raise ValueError('Имя должно начинаться с заглавной буквы и содержать только кириллицу и дефис')
        return v

    @field_validator('middle_name')
    @classmethod
    def validate_middle_name(cls, v):
        if v and len(v) > 0:
            if len(v) < 2:
                raise ValueError('The patronymic must contain at least 2 characters.')
            if not re.match(r'^[А-ЯЁ][а-яёА-ЯЁ\-]*$', v):
                raise ValueError('Отчество должно начинаться с заглавной буквы и содержать только кириллицу и дефис')
        return v

    @field_validator('birth_date')
    @classmethod
    def validate_birth_date(cls, v):
        try:
            datetime.strptime(v, "%m.%d.%Y")
        except ValueError:
            raise ValueError('Date of birth must be in the format MM.DD.YYYY')
        return v

    @field_validator('gender')
    @classmethod
    def validate_gender(cls, v):
        if v not in ['М', 'Ж']:
            raise ValueError('gender must be "М" или "Ж"')
        return v

    @field_validator('addresses')
    @classmethod
    def validate_addresses(cls, v):
        for address in v:
            if not address.value or not address.value.strip():
                raise ValueError('The address cannot be empty')
        return v

    @field_validator('phones')
    @classmethod
    def validate_phones(cls, v):
        for phone in v:
            if phone.value and not re.match(r'^\+7\(\d{3}\)\d{3}-\d{2}-\d{2}$', phone.value):
                raise ValueError('Name of the phone you need in the format +7(XXX)XXX-XX-XX')
        return v

    @field_validator('emails')
    @classmethod
    def validate_emails(cls, v):
        for email in v:
            if email.value and not re.match(r'^[A-Za-z0-9]{3,}@[A-Za-z0-9]{3,}\.[A-Za-z]{2,}$', email.value):
                raise ValueError('Electronic mail address is formatted as login@domain, login and domain minimum 3 symbolls')
        return v

class PersonOut(BaseModel):
    id: int
    last_name: str
    first_name: str
    middle_name: Optional[str]
    birth_date: date
    gender: str
    addresses: List[str] = []
    phones: List[str] = []
    emails: List[str] = []

    class Config:
        from_attributes = True
    
    @model_validator(mode='before')
    @classmethod
    def transform_relations(cls, data):
        """Transforme les objets Relation en listes de strings"""
        if isinstance(data, dict):
            return data
            
        # Si c'est un objet SQLAlchemy
        if hasattr(data, 'addresses'):
            addresses = [address.value for address in data.addresses] if data.addresses else []
            phones = [phone.value for phone in data.phones] if data.phones else []
            emails = [email.value for email in data.emails] if data.emails else []
            
            return {
                "id": data.id,
                "last_name": data.last_name,
                "first_name": data.first_name,
                "middle_name": data.middle_name,
                "birth_date": data.birth_date,
                "gender": data.gender,
                "addresses": addresses,
                "phones": phones,
                "emails": emails
            }
        return data

class PersonVersionOut(BaseModel):
    id: int
    person_id: int
    version: int
    last_name: str
    first_name: str
    middle_name: Optional[str]
    birth_date: date
    gender: str

    class Config:
        from_attributes = True

class SearchQuery(BaseModel):
    last_name: Optional[str] = None
    first_name: Optional[str] = None
    middle_name: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None