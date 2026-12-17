from fastapi import FastAPI
from database import Base, engine
from routes import claims, feedback

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ClaimSense API")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(claims.router)
app.include_router(feedback.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to ClaimSense!",
        "status": "Backend is running",
    }


@app.get("/api/v1/health")
def health():
    return {"status": "healthy"}