from datetime import datetime, timedelta
from typing import List, Dict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from .. import models

router = APIRouter()


@router.get("/calendar")
def content_calendar(user_id: int, weeks: int = 2, db: Session = Depends(get_db)) -> List[Dict[str, str]]:
	user = db.get(models.User, user_id)
	if not user:
		return []
	start = datetime.utcnow()
	items: List[Dict[str, str]] = []
	themes = [user.industry or "industry", "career", "learning", "community", "tools", "metrics"]
	for day in range(weeks * 7):
		dt = start + timedelta(days=day)
		theme = themes[day % len(themes)]
		items.append({
			"date": dt.strftime("%Y-%m-%d"),
			"theme": theme,
			"suggestion": f"Share an insight about {theme} and add 1 actionable tip.",
		})
	return items