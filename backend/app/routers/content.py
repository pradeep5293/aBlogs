from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..services.ai import generate_content

router = APIRouter()


@router.post("/generate", response_model=schemas.GenerateContentResponse)
async def generate_post_content(user_id: int, req: schemas.GenerateContentRequest, db: Session = Depends(get_db)):
	user = db.get(models.User, user_id)
	if not user:
		raise HTTPException(status_code=404, detail="User not found")
	return await generate_content(user, req)


@router.post("/ideas", response_model=schemas.ContentIdea)
async def create_idea(user_id: int, idea_in: schemas.ContentIdeaCreate, db: Session = Depends(get_db)):
	user = db.get(models.User, user_id)
	if not user:
		raise HTTPException(status_code=404, detail="User not found")
	idea = models.ContentIdea(user_id=user_id, **idea_in.model_dump())
	db.add(idea)
	db.commit()
	db.refresh(idea)
	return idea


@router.get("/ideas", response_model=List[schemas.ContentIdea])
async def list_ideas(user_id: int, db: Session = Depends(get_db)):
	return db.query(models.ContentIdea).filter(models.ContentIdea.user_id == user_id).order_by(models.ContentIdea.created_at.desc()).all()