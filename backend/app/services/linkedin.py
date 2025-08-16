from __future__ import annotations
from typing import Optional, Dict, Any
from datetime import datetime
import httpx
from sqlalchemy.orm import Session

from .. import models


async def publish_post(db: Session, user: models.User, post: models.Post, token: models.OAuthToken) -> str:
	if not user.linkedin_member_urn:
		raise ValueError("LinkedIn member URN not set. Connect LinkedIn first.")

	payload = {
		"author": user.linkedin_member_urn,
		"lifecycleState": "PUBLISHED",
		"specificContent": {
			"com.linkedin.ugc.ShareContent": {
				"shareCommentary": {"text": _compose_text(post)},
				"shareMediaCategory": "NONE",
			}
		},
		"visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
	}

	headers = {
		"Authorization": f"Bearer {token.access_token}",
		"X-Restli-Protocol-Version": "2.0.0",
		"Content-Type": "application/json",
	}

	async with httpx.AsyncClient(timeout=60) as client:
		resp = await client.post("https://api.linkedin.com/v2/ugcPosts", json=payload, headers=headers)
		if resp.status_code not in (201, 200):
			raise RuntimeError(f"LinkedIn post failed: {resp.status_code} {resp.text}")
		location = resp.headers.get("x-restli-id") or resp.headers.get("location") or ""
		return location


def _compose_text(post: models.Post) -> str:
	text = post.content_text
	if post.hashtags:
		tags = " ".join([f"#{t.lstrip('#')}" for t in post.hashtags])
		text = f"{text}\n\n{tags}"
	return text


async def fetch_metrics(db: Session, post: models.Post, token: models.OAuthToken) -> Dict[str, Any]:
	# Best-effort attempt across endpoints
	headers = {"Authorization": f"Bearer {token.access_token}", "X-Restli-Protocol-Version": "2.0.0"}
	stats = {"likes": 0, "comments": 0, "shares": 0, "impressions": 0}
	if not post.linkedin_urn:
		return stats
	async with httpx.AsyncClient(timeout=30) as client:
		try:
			# Try social actions endpoint
			resp = await client.get(f"https://api.linkedin.com/v2/socialActions/{post.linkedin_urn}", headers=headers)
			if resp.status_code == 200:
				data = resp.json()
				stats["likes"] = data.get("likesSummary", {}).get("totalLikes", 0)
				stats["comments"] = data.get("commentsSummary", {}).get("totalFirstLevelComments", 0)
				# Shares/impressions may not be direct here
				return stats
		except Exception:
			pass
	return stats