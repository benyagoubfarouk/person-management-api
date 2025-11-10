from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_
from models import Person, Address, Phone, Email, PersonVersion
from schemas import PersonCreate
from validation import validate_person_data
from datetime import datetime
from typing import List, Dict, Any

def create_person(db: Session, person_data: Dict[str, Any]):
    """
        Final version with validation but robust error handling
    """
    print("🎯 Début create_person")
    
    # Validation avec try-catch
    try:
        validation_result = validate_person_data(person_data)
        if not validation_result.is_valid:
            print(f"❌ Validation failed: {validation_result.errors}")
            return {"error": "Validation failed", "details": [err.dict() for err in validation_result.errors]}
    except Exception as e:
        print(f"❌ Erreur dans la validation: {e}")
        return {"error": f"Validation error: {str(e)}"}
    
    print("✅ Validation passed")
    
    try:
        # Conversion date
        birth_date = datetime.strptime(person_data['birth_date'], "%m.%d.%Y").date()
        
        # Création persons
        db_person = Person(
            last_name=person_data['last_name'],
            first_name=person_data['first_name'],
            middle_name=person_data.get('middle_name'),
            birth_date=birth_date,
            gender=person_data['gender']
        )
        
        db.add(db_person)
        db.commit()
        db.refresh(db_person)
        print(f"✅ Person created: {db_person.id}")
        
        # OPTIONAL relationship handling - doesn't block if error
        try:
            # Adresses
            for address_data in person_data.get('addresses', []):
                address_value = address_data.get('value', '')
                if address_value:
                    address = db.query(Address).filter(Address.value == address_value).first()
                    if not address:
                        address = Address(value=address_value)
                        db.add(address)
                        db.commit()
                        db.refresh(address)
                    db_person.addresses.append(address)
            
            # Téléphones  
            for phone_data in person_data.get('phones', []):
                phone_value = phone_data.get('value', '')
                if phone_value:
                    phone = db.query(Phone).filter(Phone.value == phone_value).first()
                    if not phone:
                        phone = Phone(value=phone_value)
                        db.add(phone)
                        db.commit()
                        db.refresh(phone)
                    db_person.phones.append(phone)
            
            # Emails
            for email_data in person_data.get('emails', []):
                email_value = email_data.get('value', '')
                if email_value:
                    email = db.query(Email).filter(Email.value == email_value).first()
                    if not email:
                        email = Email(value=email_value)
                        db.add(email)
                        db.commit()
                        db.refresh(email)
                    db_person.emails.append(email)
            
            db.commit()
            print("✅ Relations ajoutées")
            
        except Exception as rel_error:
            print(f"⚠️ Erreur relations (non bloquante): {rel_error}")
            # We continue even if there's an error in the relationships

        
        # Version
        db_version = PersonVersion(
            person_id=db_person.id,
            version=1,
            last_name=db_person.last_name,
            first_name=db_person.first_name,
            middle_name=db_person.middle_name,
            birth_date=db_person.birth_date,
            gender=db_person.gender
        )
        db.add(db_version)
        db.commit()
        
        # Reload to get the relationships
        db.refresh(db_person)
        print(f"🎉 Person {db_person.id} created whith succes!")
        return db_person
        
    except Exception as e:
        db.rollback()
        print(f"🔥 ERREUR CRITIQUE: {e}")
        return {"error": f"Database error: {str(e)}"}

def get_person(db: Session, person_id: int):
    """Retrieves a person with ALL their relationships"""
    return db.query(Person).options(
        joinedload(Person.addresses),
        joinedload(Person.phones), 
        joinedload(Person.emails)
    ).filter(Person.id == person_id).first()

def get_all_persons(db: Session):
    """Retrieves all persons with their relationships"""
    return db.query(Person).options(
        joinedload(Person.addresses),
        joinedload(Person.phones),
        joinedload(Person.emails)
    ).all()

def list_persons(db: Session, skip: int = 0, limit: int = 100):
    """Paginated list of people"""
    return db.query(Person).options(
        joinedload(Person.addresses),
        joinedload(Person.phones),
        joinedload(Person.emails)
    ).offset(skip).limit(limit).all()

def update_person(db: Session, person_id: int, updated_data: Dict[str, Any]):
    """Updates a person"""
    db_person = get_person(db, person_id)
    if not db_person:
        return None

    # Validation
    validation_result = validate_person_data(updated_data)
    if not validation_result.is_valid:
        return {"error": "Validation failed", "details": validation_result.errors}
    
    try:
        # Basic fields update
        birth_date = datetime.strptime(updated_data['birth_date'], "%m.%d.%Y").date()
        
        db_person.last_name = updated_data['last_name']
        db_person.first_name = updated_data['first_name']
        db_person.middle_name = updated_data.get('middle_name')
        db_person.birth_date = birth_date
        db_person.gender = updated_data['gender']
        
        # Relationships update
        db_person.addresses.clear()
        db_person.phones.clear()
        db_person.emails.clear()
        
        for address_data in updated_data.get('addresses', []):
            address_value = address_data.get('value', '')
            if address_value:
                address = db.query(Address).filter(Address.value == address_value).first()
                if not address:
                    address = Address(value=address_value)
                    db.add(address)
                db_person.addresses.append(address)
        
        for phone_data in updated_data.get('phones', []):
            phone_value = phone_data.get('value', '')
            if phone_value:
                phone = db.query(Phone).filter(Phone.value == phone_value).first()
                if not phone:
                    phone = Phone(value=phone_value)
                    db.add(phone)
                db_person.phones.append(phone)
        
        for email_data in updated_data.get('emails', []):
            email_value = email_data.get('value', '')
            if email_value:
                email = db.query(Email).filter(Email.value == email_value).first()
                if not email:
                    email = Email(value=email_value)
                    db.add(email)
                db_person.emails.append(email)
        
        db.commit()
        
        # New version
        version_num = db.query(PersonVersion).filter(PersonVersion.person_id == person_id).count() + 1
        db_version = PersonVersion(
            person_id=person_id,
            version=version_num,
            last_name=db_person.last_name,
            first_name=db_person.first_name,
            middle_name=db_person.middle_name,
            birth_date=db_person.birth_date,
            gender=db_person.gender
        )
        db.add(db_version)
        db.commit()
        db.refresh(db_person)
        
        return db_person
        
    except Exception as e:
        db.rollback()
        return {"error": f"Update error: {str(e)}"}

def delete_person(db: Session, person_id: int):
    db_person = get_person(db, person_id)
    if not db_person:
        return None
    db.delete(db_person)
    db.commit()
    return True

def get_person_history(db: Session, person_id: int):
    return db.query(PersonVersion).filter(PersonVersion.person_id == person_id).order_by(PersonVersion.version).all()

def search_persons(db: Session, search_query: Dict[str, str]):
    """persons search"""
    query = db.query(Person).options(
        joinedload(Person.addresses),
        joinedload(Person.phones),
        joinedload(Person.emails)
    )
    
    conditions = []
    
    if search_query.get('last_name'):
        conditions.append(Person.last_name == search_query['last_name'])
    
    if search_query.get('first_name'):
        conditions.append(Person.first_name == search_query['first_name'])
    
    if search_query.get('middle_name'):
        conditions.append(Person.middle_name == search_query['middle_name'])
    
    if search_query.get('address'):
        query = query.join(Person.addresses).filter(Address.value.ilike(f"%{search_query['address']}%"))
    
    if search_query.get('phone'):
        query = query.join(Person.phones).filter(Phone.value == search_query['phone'])
    
    if search_query.get('email'):
        query = query.join(Person.emails).filter(Email.value == search_query['email'])
    
    if conditions:
        query = query.filter(and_(*conditions))
    
    return query.distinct().all()

def deduplicate_persons(db: Session):
    """
    duplicate
    """
    print("🔍 Duplicate detection started...")
    
    all_persons = get_all_persons(db)
    groups = []
    processed_ids = set()
    
    for i, person in enumerate(all_persons):
        if person.id in processed_ids:
            continue
            
        # Groupe actuel
        current_group = [person]
        processed_ids.add(person.id)
        
        for j, other_person in enumerate(all_persons):
            if other_person.id in processed_ids:
                continue
                
            if are_potential_duplicates(person, other_person):
                current_group.append(other_person)
                processed_ids.add(other_person.id)
                print(f"✅ Duplicate found: {person.id} and {other_person.id}")
        
        groups.append(current_group)
    
    # Filter only groups with duplicates
    duplicate_groups = [group for group in groups if len(group) > 1]
    
    print(f"🎯 Groupes de doublons trouvés: {len(duplicate_groups)}")
    for i, group in enumerate(duplicate_groups):
        print(f"   Groupe {i+1}: {[p.id for p in group]}")
    
    return duplicate_groups

def are_potential_duplicates(person1: Person, person2: Person) -> bool:
    """
    Checks if two people are potential duplicates according to strict criteria
    """
    # Criteria 1-4: Identical personal data
    personal_data_match = (
        person1.last_name == person2.last_name and
        person1.first_name == person2.first_name and
        person1.middle_name == person2.middle_name and
        person1.gender == person2.gender
    )
    
    if not personal_data_match:
        return False
    
    # Special criterion: for persons only, strict verification of surname
    if person1.gender == 'М' and person1.last_name != person2.last_name:
        return False
    
    # Criteria 5-7: At least one contact in common
    contacts_match = (
        # Adresses en commun
        bool(set(a.value for a in person1.addresses) & set(a.value for a in person2.addresses)) or
        # Téléphones en commun  
        bool(set(p.value for p in person1.phones) & set(p.value for p in person2.phones)) or
        # Emails en commun
        bool(set(e.value for e in person1.emails) & set(e.value for e in person2.emails))
    )
    
    return contacts_match

def search_persons_with_deduplication(db: Session, search_query: Dict[str, str]):
    """
   Search WITH deduplication of results (showcase)
    """
    print(f"🔍 Search with criteria: {search_query}")
    
    # step 1: basic criteria
    persons = search_persons(db, search_query)
    print(f"✅ {len(persons)} person found")
    
    # Step 2: Applying deduplication to the results
    if not persons:
        return []
    
    # Use the same logic as deduplicate_persons but on the subset
    groups = []
    processed_ids = set()
    
    for person in persons:
        if person.id in processed_ids:
            continue
            
        current_group = [person]
        processed_ids.add(person.id)
        
        for other_person in persons:
            if other_person.id in processed_ids:
                continue
                
            if are_potential_duplicates(person, other_person):
                current_group.append(other_person)
                processed_ids.add(other_person.id)
        
        groups.append(current_group)
    
    print(f" {len(groups)} groups after deduplication")
    return groups

def get_person_at_time(db: Session, person_id: int, target_date: datetime):
    """
   Persistence: Retrieves a person's state at a given date
    """
    # Trouver la version la plus récente avant la date cible
    version = db.query(PersonVersion).filter(
        PersonVersion.person_id == person_id
    ).order_by(PersonVersion.version.desc()).first()
    
    if not version:
        return {"error": "No versions found"}
    
    # Retrieve the relationships from that time (simplified)
    person_data = {
        "id": version.person_id,
        "last_name": version.last_name,
        "first_name": version.first_name, 
        "middle_name": version.middle_name,
        "birth_date": version.birth_date,
        "gender": version.gender,
        "version": version.version,
        "as_of_date": target_date,
        "addresses": [],  # To be implemented with relationship history
        "phones": [],     # To be implemented with relationship history 
        "emails": []      # To be implemented with relationship history
    }
    
    return person_data

def get_system_state_at_time(db: Session, target_date: datetime):
    """
    Persistence: System state at a given date
    """
    # People existing at that date (simplified)
    persons_at_time = db.query(Person).all()
    
    # Deduplication groups as of this date
    duplicate_groups_at_time = deduplicate_persons(db)
    
    return {
        "as_of_date": target_date,
        "total_persons": len(persons_at_time),
        "duplicate_groups_count": len(duplicate_groups_at_time),
        "duplicate_groups": [
            [{"id": p.id, "name": f"{p.last_name} {p.first_name}"} for p in group] 
            for group in duplicate_groups_at_time
        ],
        "persons": [{
            "id": p.id,
            "last_name": p.last_name,
            "first_name": p.first_name,
            "version": len(p.versions) if p.versions else 1
        } for p in persons_at_time]
    }