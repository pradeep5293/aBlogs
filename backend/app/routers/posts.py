from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas

router = APIRouter()


@router.post("/", response_model=schemas.Post)
def create_post(user_id: int, post_in: schemas.PostCreate, db: Session = Depends(get_db)):
	user = db.get(models.User, user_id)
	if not user:
		raise HTTPException(status_code=404, detail="User not found")
	post = models.Post(user_id=user_id, **post_in.model_dump())
	db.add(post)
	db.commit()
	db.refresh(post)
	return post


@router.get("/", response_model=List[schemas.Post])
def list_posts(user_id: int, limit: int = Query(50, le=200), db: Session = Depends(get_db)):
	return (
		db.query(models.Post)
		.filter(models.Post.user_id == user_id)
		.order_by(models.Post.created_at.desc())
		.limit(limit)
		.all()
	)


@router.get("/{post_id}", response_model=schemas.Post)
def get_post(post_id: int, db: Session = Depends(get_db)):
	post = db.get(models.Post, post_id)
	if not post:
		raise HTTPException(status_code=404, detail="Post not found")
	return post


@router.patch("/{post_id}", response_model=schemas.Post)
def update_post(post_id: int, post_in: schemas.PostUpdate, db: Session = Depends(get_db)):
	post = db.get(models.Post, post_id)
	if not post:
		raise HTTPException(status_code=404, detail="Post not found")
	for key, value in post_in.model_dump(exclude_unset=True).items():
		setattr(post, key, value)
	db.add(post)
	db.commit()
	db.refresh(post)
	return post