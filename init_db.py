from database import engine, Base
from models import Person, Address, Phone, Email, PersonVersion, person_address, person_phone, person_email

def init_database():
    print("🔄 Création des tables dans la base 'person_db'...")
    try:
        # Créer toutes les tables
        Base.metadata.create_all(bind=engine)
        print("✅ Tables créées avec succès dans 'person_db'")
        
        # Vérifier les tables créées
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"📊 Tables dans person_db: {tables}")
        
    except Exception as e:
        print(f"❌ Erreur lors de la création des tables: {e}")

if __name__ == "__main__":
    init_database()