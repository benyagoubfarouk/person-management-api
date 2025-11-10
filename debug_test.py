from database import SessionLocal
from models import Person, Address, Phone, Email
from datetime import datetime
import traceback

def debug_create():
    db = SessionLocal()
    try:
        print("🔍 Début du debug...")
        
        # Test données
        test_data = {
            "last_name": "Иванов",
            "first_name": "Иван", 
            "middle_name": "Иванович",
            "birth_date": "12.25.1990",
            "gender": "М",
            "addresses": [{"value": "Москва, ул. Ленина, 1"}],
            "phones": [{"value": "+7(123)456-78-90"}],
            "emails": [{"value": "ivan@mail.com"}]
        }
        
        print("✅ Données de test prêtes")
        
        # Conversion date
        birth_date = datetime.strptime(test_data['birth_date'], "%m.%d.%Y").date()
        print(f"✅ Date convertie: {birth_date}")
        
        # Création personne
        person = Person(
            last_name=test_data['last_name'],
            first_name=test_data['first_name'],
            middle_name=test_data['middle_name'],
            birth_date=birth_date,
            gender=test_data['gender']
        )
        
        db.add(person)
        db.commit()
        db.refresh(person)
        print(f"✅ Personne créée: ID {person.id}")
        
        # Test adresses
        address = Address(value=test_data['addresses'][0]['value'])
        db.add(address)
        db.commit()
        db.refresh(address)
        person.addresses.append(address)
        db.commit()
        print("✅ Adresse ajoutée")
        
        print("🎉 Tous les tests passent!")
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")
        print("📋 Stack trace:")
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    debug_create()