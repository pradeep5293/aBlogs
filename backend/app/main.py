from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import Base, engine
from .routers import users, posts, content, linkedin, analytics, strategy
from .services.scheduler import SchedulerService

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.add_middleware(
	CORSMiddleware,
	allow_origins=settings.allowed_origins,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(users.router, prefix=settings.api_prefix + "/users", tags=["users"])
app.include_router(posts.router, prefix=settings.api_prefix + "/posts", tags=["posts"])
app.include_router(content.router, prefix=settings.api_prefix + "/content", tags=["content"])
app.include_router(linkedin.router, prefix=settings.api_prefix + "/linkedin", tags=["linkedin"])
app.include_router(analytics.router, prefix=settings.api_prefix + "/analytics", tags=["analytics"])
app.include_router(strategy.router, prefix=settings.api_prefix + "/strategy", tags=["strategy"])

scheduler_service = SchedulerService()


@app.on_event("startup")
async def on_startup():
	scheduler_service.start()


@app.get(settings.api_prefix + "/health")
async def health():
	return {"status": "ok", "environment": settings.environment}