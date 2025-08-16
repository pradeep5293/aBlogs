from datetime import datetime, timezone
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.orm import Session

from ..database import SessionLocal
from .. import models
from .linkedin import publish_post, fetch_metrics


class SchedulerService:
	def __init__(self):
		self.scheduler = AsyncIOScheduler(timezone="UTC")

	def start(self):
		# Every minute: publish scheduled posts
		self.scheduler.add_job(self.publish_due_posts, IntervalTrigger(seconds=60))
		# Every 10 minutes: collect metrics
		self.scheduler.add_job(self.collect_metrics, IntervalTrigger(minutes=10))
		self.scheduler.start()

	async def publish_due_posts(self):
		now = datetime.now(timezone.utc).replace(tzinfo=None)
		db: Session = SessionLocal()
		try:
			posts = (
				db.query(models.Post)
				.filter(models.Post.status == models.PostStatus.scheduled)
				.filter(models.Post.scheduled_for != None)
				.filter(models.Post.scheduled_for <= now)
				.all()
			)
			for post in posts:
				user = db.get(models.User, post.user_id)
				token = (
					db.query(models.OAuthToken)
					.filter(models.OAuthToken.user_id == post.user_id, models.OAuthToken.provider == "linkedin")
					.first()
				)
				if not token or not user:
					post.status = models.PostStatus.failed
					post.error_message = "Missing LinkedIn token or user"
					db.add(post)
					continue
				try:
					urn = await publish_post(db, user, post, token)
					post.linkedin_urn = urn
					post.posted_at = datetime.utcnow()
					post.status = models.PostStatus.posted
					db.add(post)
				except Exception as e:
					post.status = models.PostStatus.failed
					post.error_message = str(e)
					db.add(post)
			db.commit()
		finally:
			db.close()

	async def collect_metrics(self):
		db: Session = SessionLocal()
		try:
			posts = db.query(models.Post).filter(models.Post.status == models.PostStatus.posted).all()
			for post in posts:
				token = (
					db.query(models.OAuthToken)
					.filter(models.OAuthToken.user_id == post.user_id, models.OAuthToken.provider == "linkedin")
					.first()
				)
				if not token:
					continue
				stats = await fetch_metrics(db, post, token)
				metric = models.EngagementMetric(
					post_id=post.id,
					likes=stats.get("likes", 0),
					comments=stats.get("comments", 0),
					shares=stats.get("shares", 0),
					impressions=stats.get("impressions", 0),
				)
				db.add(metric)
			db.commit()
		finally:
			db.close()