from fastapi import FastAPI

app = FastAPI(title="Parcel Backend", version="0.1.0")


@app.get("/")
def root():
    return {"message": "parcel-backend is running"}


@app.get("/health")
def health():
    return {"status": "ok"}