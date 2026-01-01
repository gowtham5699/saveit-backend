from fastapi import FastAPI
from app.database import Base, engine
from app.auth.routes import router as auth_router
from app.routes.analytics import router as analytics_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="SaveIt API")

app.include_router(auth_router)
app.include_router(analytics_router)

origins = [
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "SaveIt backend is running"}
