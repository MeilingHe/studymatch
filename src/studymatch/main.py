from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from studymatch.api.programs import router as programs_router
from studymatch.api.universities import router as universities_router


app = FastAPI(
    title="StudyMatch API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    programs_router,
    prefix="/api/v1",
)

app.include_router(
    universities_router,
    prefix="/api/v1",
)

@app.get("/")
def root():
    return {"message": "StudyMatch API is running"}


