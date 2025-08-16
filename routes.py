from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from sqlalchemy import text
from config import SessionLocal
from models import Credit

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/api/credits/{user_id}")
def get_credits(user_id: int, db: Session = Depends(get_db)):
    credit = db.query(Credit).filter(Credit.user_id == user_id).first()
    if not credit:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "user_id": user_id,
        "credits": credit.credits,
        "last_updated": credit.last_updated
    }

@router.post("/api/credits/{user_id}/add")
def add_credits(user_id: int, amount: dict, db: Session = Depends(get_db)):
    credit = db.query(Credit).filter(Credit.user_id == user_id).first()
    if not credit:
        raise HTTPException(status_code=404, detail="User not found")
    credit.credits += amount.get("amount", 0)
    credit.last_updated = datetime.utcnow()
    db.commit()
    return {"message": "Credits added", "new_balance": credit.credits}

@router.post("/api/credits/{user_id}/deduct")
def deduct_credits(user_id: int, amount: dict, db: Session = Depends(get_db)):
    credit = db.query(Credit).filter(Credit.user_id == user_id).first()
    if not credit:
        raise HTTPException(status_code=404, detail="User not found")
    if credit.credits - amount.get("amount", 0) < 0:
        raise HTTPException(status_code=400, detail="Insufficient credits")
    credit.credits -= amount.get("amount", 0)
    credit.last_updated = datetime.utcnow()
    db.commit()
    return {"message": "Credits deducted", "new_balance": credit.credits}

@router.patch("/api/credits/{user_id}/reset")
def reset_credits(user_id: int, db: Session = Depends(get_db)):
    credit = db.query(Credit).filter(Credit.user_id == user_id).first()
    if not credit:
        raise HTTPException(status_code=404, detail="User not found")
    credit.credits = 0
    credit.last_updated = datetime.utcnow()
    db.commit()
    return {"message": "Credits reset"}

@router.post("/api/schema/update")
def update_schema(data: dict, db: Session = Depends(get_db)):
    alter_query = data.get("alter_query")
    if not alter_query:
        raise HTTPException(status_code=400, detail="No SQL provided")
    try:
        db.execute(text(alter_query))
        db.commit()
        return {"message": "Schema updated successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
