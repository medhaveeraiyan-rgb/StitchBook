from fastapi import FastAPI

app = FastAPI(
    title="StitchBook API",
    version="0.1.0"
)

@app.get("/")
def read_root():
    return {"message": "StitchBook API is running"}