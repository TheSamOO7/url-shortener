from fastapi import FastAPI
from app.routers import auth, url

app = FastAPI(
    title="URL Shortener API",
    description="Production-ready URL shortener with analytics, auth, and rate limiting",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(url.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}