from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
print(f"URL de connexion: {DATABASE_URL}")

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT current_database(), version()"))
        db_name, db_version = result.fetchone()
        print(f" Connexion réussie à la base: {db_name}")
        print(f" Version PostgreSQL: {db_version}")
        
        # Verfication of tables
        result = conn.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """))
        tables = [row[0] for row in result.fetchall()]
        print(f"📋 Tables existantes: {tables}")
        
except Exception as e:
    print(f" Erreur de connexion: {e}")