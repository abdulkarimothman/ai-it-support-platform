from fastapi import FastAPI

app = FastAPI(title="AI IT Support Platform")


@app.get("/health")
def health():
    return {"status": "ok"}