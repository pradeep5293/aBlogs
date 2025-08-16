from typing import Dict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..database import get_db
from .. import models

router = APIRouter()


@router.get("/summary")
def summary(user_id: int, db: Session = Depends(get_db)) -> Dict[str, int]:
	likes = db.query(func.coalesce(func.sum(models.EngagementMetric.likes), 0)).join(models.Post).filter(models.Post.user_id == user_id).scalar() or 0
	comments = db.query(func.coalesce(func.sum(models.EngagementMetric.comments), 0)).join(models.Post).filter(models.Post.user_id == user_id).scalar() or 0
	shares = db.query(func.coalesce(func.sum(models.EngagementMetric.shares), 0)).join(models.Post).filter(models.Post.user_id == user_id).scalar() or 0
	impressions = db.query(func.coalesce(func.sum(models.EngagementMetric.impressions), 0)).join(models.Post).filter(models.Post.user_id == user_id).scalar() or 0
	return {"likes": likes, "comments": comments, "shares": shares, "impressions": impressions}