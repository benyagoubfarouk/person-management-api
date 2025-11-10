from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional

# Import from your project modules
from database import SessionLocal, engine, Base
import crud
import schemas

# Creating the tables and the router
Base.metadata.create_all(bind=engine)
router = APIRouter()

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Existing roots
@router.post("/", response_model=schemas.PersonOut)
def create_person(person: schemas.PersonCreate, db: Session = Depends(get_db)):
    try:
        print("🚀 Route /api/persons/ called")
        result = crud.create_person(db, person.model_dump())
        
        if isinstance(result, dict) and 'error' in result:
            print(f"❌ Erreur CRUD: {result}")
            raise HTTPException(status_code=400, detail=result)
        
        print(f"✅ Succès - Personne créée: {result.id}")
        return result
        
    except Exception as e:
        print(f"🔥 Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error internal: {str(e)}")

@router.get("/", response_model=List[schemas.PersonOut])
def list_persons(db: Session = Depends(get_db)):
    return crud.get_all_persons(db)

@router.get("/{person_id}", response_model=schemas.PersonOut)
def get_person(person_id: int, db: Session = Depends(get_db)):
    person = crud.get_person(db, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    return person

@router.put("/{person_id}", response_model=schemas.PersonOut)
def update_person(person_id: int, updated: schemas.PersonCreate, db: Session = Depends(get_db)):
    person = crud.update_person(db, person_id, updated.model_dump())
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    if isinstance(person, dict) and 'error' in person:
        raise HTTPException(status_code=400, detail=person)
    return person

@router.delete("/{person_id}")
def delete_person(person_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_person(db, person_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Person not found")
    return {"message": "Person deleted"}

@router.get("/{person_id}/history", response_model=List[schemas.PersonVersionOut])
def person_history(person_id: int, db: Session = Depends(get_db)):
    history = crud.get_person_history(db, person_id)
    if not history:
        raise HTTPException(status_code=404, detail="Aucun historique trouvé")
    return history

@router.post("/search", response_model=List[schemas.PersonOut])
def search_persons(
    last_name: Optional[str] = Query(None),
    first_name: Optional[str] = Query(None),
    middle_name: Optional[str] = Query(None),
    address: Optional[str] = Query(None),
    phone: Optional[str] = Query(None),
    email: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    search_query = {
        'last_name': last_name,
        'first_name': first_name,
        'middle_name': middle_name,
        'address': address,
        'phone': phone,
        'email': email
    }
    
    search_query = {k: v for k, v in search_query.items() if v is not None}
    
    if not search_query:
        raise HTTPException(status_code=400, detail="At least one search criterion must be specified")
    
    return crud.search_persons(db, search_query)

@router.get("/deduplicate/groups", response_model=List[List[schemas.PersonOut]])
def get_deduplication_groups(db: Session = Depends(get_db)):
    return crud.deduplicate_persons(db)

# NOUVELLES ROUTES POUR L'ÉNONCÉ
@router.post("/search-deduplicated", response_model=List[List[schemas.PersonOut]])
def search_persons_deduplicated(
    last_name: Optional[str] = Query(None),
    first_name: Optional[str] = Query(None), 
    middle_name: Optional[str] = Query(None),
    address: Optional[str] = Query(None),
    phone: Optional[str] = Query(None),
    email: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    VITRINE: Recherche avec dédoublonnage automatique
    """
    search_query = {
        'last_name': last_name,
        'first_name': first_name,
        'middle_name': middle_name,
        'address': address,
        'phone': phone,
        'email': email
    }
    
    search_query = {k: v for k, v in search_query.items() if v is not None}
    
    if not search_query:
        raise HTTPException(status_code=400, detail="At least one search criterion must be specified")
    
    return crud.search_persons_with_deduplication(db, search_query)

@router.get("/{person_id}/history/{target_date}")
def get_person_at_time(
    person_id: int,
    target_date: str,  # Format: YYYY-MM-DD
    db: Session = Depends(get_db)
):
    """
    PERSISTANCE: Retrieves a person's state at a given date
    """
    try:
        target_datetime = datetime.strptime(target_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Format of date invalid. Use YYYY-MM-DD")
    
    result = crud.get_person_at_time(db, person_id, target_datetime)
    
    if isinstance(result, dict) and 'error' in result:
        raise HTTPException(status_code=404, detail=result['error'])
    
    return result

@router.get("/system/state/{target_date}")
def get_system_state_at_time(
    target_date: str,  # Format: YYYY-MM-DD
    db: Session = Depends(get_db)
):
    """
    PERSISTANCE: Complete state of the system at a given date
    """
    try:
        target_datetime = datetime.strptime(target_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Format of date invalide. Use YYYY-MM-DD")
    
    return crud.get_system_state_at_time(db, target_datetime)
