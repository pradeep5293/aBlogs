from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas

router = APIRouter()


@router.post("/", response_model=schemas.User)
def create_user(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
	user = models.User(**user_in.model_dump())
	db.add(user)
	db.commit()
	db.refresh(user)
	return user


@router.get("/{user_id}", response_model=schemas.User)
def get_user(user_id: int, db: Session = Depends(get_db)):
	user = db.get(models.User, user_id)
	if not user:
		raise HTTPException(status_code=404, detail="User not found")
	return user