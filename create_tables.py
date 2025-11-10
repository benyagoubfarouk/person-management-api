from database import Base, engine
from models import *

print("📦 Création des tables en cours...")
Base.metadata.create_all(bind=engine)
print("✅ Tables créées avec succès dans la base people_db !")