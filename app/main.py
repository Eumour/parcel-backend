from fastapi import FastAPI

from app import models  # noqa: F401
from app.database import Base, engine
from app.routers import auth, packages

app = FastAPI(title="Parcel Backend", version="0.4.0")

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(packages.router)


@app.get("/")
def root():
    return {"message": "parcel-backend is running"}


@app.get("/health")
def health():
    return {"status": "ok"}
