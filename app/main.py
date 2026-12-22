from fastapi import FastAPI

from app import models  # noqa: F401
from app.database import Base, engine

app = FastAPI(title="Parcel Backend", version="0.2.0")

Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"message": "parcel-backend is running"}


@app.get("/health")
def health():
    return {"status": "ok"}