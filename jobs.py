from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from datetime import datetime
from config import SessionLocal
from models import Credit

def add_daily_credits():
    db: Session = SessionLocal()
    try:
        credits = db.query(Credit).all()
        for c in credits:
            c.credits += 5
            c.last_updated = datetime.utcnow()
        db.commit()
    finally:
        db.close()

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(add_daily_credits, "cron", hour=0, minute=0)  # Midnight UTC
    scheduler.start()
