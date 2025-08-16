from fastapi import FastAPI
from config import engine, Base
from routes import router
from jobs import start_scheduler

app = FastAPI(title="LawVriksh Credit Service")

app.include_router(router)

@app.on_event("startup")
def startup_event():
    start_scheduler()
