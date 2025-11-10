from sqlalchemy import Column, Integer, String, Date, Table, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

# Association tables for many-to-many relationships
person_address = Table(
    'person_address', Base.metadata,
    Column('person_id', Integer, ForeignKey('persons.id')),
    Column('address_id', Integer, ForeignKey('addresses.id'))
)

person_phone = Table(
    'person_phone', Base.metadata,
    Column('person_id', Integer, ForeignKey('persons.id')),
    Column('phone_id', Integer, ForeignKey('phones.id'))
)

person_email = Table(
    'person_email', Base.metadata,
    Column('person_id', Integer, ForeignKey('persons.id')),
    Column('email_id', Integer, ForeignKey('emails.id'))
)

class Person(Base):
    __tablename__ = "persons"

    id = Column(Integer, primary_key=True, index=True)
    last_name = Column(String(100), nullable=False)
    first_name = Column(String(100), nullable=False)
    middle_name = Column(String(100), nullable=True)
    birth_date = Column(Date, nullable=False)
    gender = Column(String(1), nullable=False)

    # Relations
    addresses = relationship("Address", secondary=person_address, back_populates="persons")
    phones = relationship("Phone", secondary=person_phone, back_populates="persons")
    emails = relationship("Email", secondary=person_email, back_populates="persons")
    versions = relationship("PersonVersion", back_populates="person", cascade="all, delete-orphan")

class Address(Base):
    __tablename__ = "addresses"
    
    id = Column(Integer, primary_key=True, index=True)
    value = Column(String(500), nullable=False, unique=True)
    
    persons = relationship("Person", secondary=person_address, back_populates="addresses")

class Phone(Base):
    __tablename__ = "phones"
    
    id = Column(Integer, primary_key=True, index=True)
    value = Column(String(20), nullable=False, unique=True)
    
    persons = relationship("Person", secondary=person_phone, back_populates="phones")

class Email(Base):
    __tablename__ = "emails"
    
    id = Column(Integer, primary_key=True, index=True)
    value = Column(String(100), nullable=False, unique=True)
    
    persons = relationship("Person", secondary=person_email, back_populates="emails")

class PersonVersion(Base):
    __tablename__ = "person_versions"

    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("persons.id"))
    version = Column(Integer)
    last_name = Column(String(100))
    first_name = Column(String(100))
    middle_name = Column(String(100))
    birth_date = Column(Date)
    gender = Column(String(1))

    person = relationship("Person", back_populates="versions")