from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from urllib.parse import urlencode
import httpx

from ..database import get_db
from .. import models
from ..config import settings

router = APIRouter()


@router.get("/auth-url")
def get_auth_url(user_id: int = Query(..., description="Local user id to bind tokens")):
	if not settings.linkedin_client_id or not settings.linkedin_redirect_uri:
		raise HTTPException(status_code=500, detail="LinkedIn OAuth not configured")
	params = {
		"response_type": "code",
		"client_id": settings.linkedin_client_id,
		"redirect_uri": settings.linkedin_redirect_uri,
		"scope": settings.linkedin_scope,
		"state": str(user_id),
	}
	return {"url": f"https://www.linkedin.com/oauth/v2/authorization?{urlencode(params)}"}


@router.get("/callback")
async def oauth_callback(code: str, state: str, db: Session = Depends(get_db)):
	user_id = int(state)
	user = db.get(models.User, user_id)
	if not user:
		raise HTTPException(status_code=404, detail="User not found")
	if not settings.linkedin_client_id or not settings.linkedin_client_secret or not settings.linkedin_redirect_uri:
		raise HTTPException(status_code=500, detail="LinkedIn OAuth not configured")

	async with httpx.AsyncClient(timeout=30) as client:
		data = {
			"grant_type": "authorization_code",
			"code": code,
			"redirect_uri": settings.linkedin_redirect_uri,
			"client_id": settings.linkedin_client_id,
			"client_secret": settings.linkedin_client_secret,
		}
		resp = await client.post("https://www.linkedin.com/oauth/v2/accessToken", data=data)
		if resp.status_code != 200:
			raise HTTPException(status_code=400, detail=f"Token exchange failed: {resp.text}")
		tok = resp.json()
		expires_in = int(tok.get("expires_in", 0))
		expires_at = datetime.utcnow() + timedelta(seconds=expires_in) if expires_in else None

		token = db.query(models.OAuthToken).filter(models.OAuthToken.user_id == user_id, models.OAuthToken.provider == "linkedin").first()
		if token is None:
			token = models.OAuthToken(
				user_id=user_id,
				provider="linkedin",
				access_token=tok["access_token"],
				refresh_token=tok.get("refresh_token"),
				expires_at=expires_at,
				scope=settings.linkedin_scope,
			)
			db.add(token)
		else:
			token.access_token = tok["access_token"]
			token.refresh_token = tok.get("refresh_token")
			token.expires_at = expires_at
			token.scope = settings.linkedin_scope
		db.commit()
		db.refresh(token)

		# Fetch profile to store member URN
		headers = {"Authorization": f"Bearer {token.access_token}"}
		me = await client.get("https://api.linkedin.com/v2/me", headers=headers)
		if me.status_code == 200:
			data = me.json()
			urn = data.get("id")
			if urn:
				user.linkedin_member_urn = f"urn:li:person:{urn}"
				db.add(user)
				db.commit()

	return {"status": "connected"}


@router.get("/me")
async def me(user_id: int, db: Session = Depends(get_db)):
	token = db.query(models.OAuthToken).filter(models.OAuthToken.user_id == user_id, models.OAuthToken.provider == "linkedin").first()
	if not token:
		raise HTTPException(status_code=404, detail="LinkedIn not connected")
	async with httpx.AsyncClient(timeout=30) as client:
		headers = {"Authorization": f"Bearer {token.access_token}"}
		resp = await client.get("https://api.linkedin.com/v2/me", headers=headers)
		if resp.status_code != 200:
			raise HTTPException(status_code=resp.status_code, detail=resp.text)
		return resp.json()