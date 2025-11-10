from fastapi import FastAPI
from routes.person_routes import router as person_router

app = FastAPI(
    title="Person Management API",
    description="API для управления персонами с валидацией, дедубликацией и поиском",
    version="1.0.0"
)

app.include_router(person_router, prefix="/api/persons", tags=["Persons"])

@app.get("/")
def root():
    return {"message": "Person Management API"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "API is running"}