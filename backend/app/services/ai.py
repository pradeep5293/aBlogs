from typing import List, Optional
from ..config import settings
from .. import schemas

try:
	from openai import OpenAI
	openai_client: Optional[OpenAI] = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
except Exception:
	openai_client = None


SYSTEM_PROMPT = (
	"You are an expert LinkedIn content strategist. Generate concise, high-signal LinkedIn content that is helpful, specific, and engaging."
)


async def generate_content(user, req: schemas.GenerateContentRequest) -> schemas.GenerateContentResponse:
	seed_hashtags = req.hashtags or []
	if openai_client is None:
		content_text = _fallback_template(user, req)
		return schemas.GenerateContentResponse(content_text=content_text, hashtags=_auto_hashtags(content_text, seed_hashtags))

	prompt = _build_prompt(user, req)
	try:
		response = openai_client.chat.completions.create(
			model=settings.openai_model,
			messages=[
				{"role": "system", "content": SYSTEM_PROMPT},
				{"role": "user", "content": prompt},
			],
			temperature=0.7,
			max_tokens=600,
		)
		text = response.choices[0].message.content.strip() if response.choices else _fallback_template(user, req)
		return schemas.GenerateContentResponse(content_text=text, hashtags=_auto_hashtags(text, seed_hashtags))
	except Exception:
		text = _fallback_template(user, req)
		return schemas.GenerateContentResponse(content_text=text, hashtags=_auto_hashtags(text, seed_hashtags))


def _build_prompt(user, req: schemas.GenerateContentRequest) -> str:
	desc = [
		f"User: {user.name or ''} | Industry: {user.industry or ''} | Headline: {user.headline or ''}",
		f"Tone: {req.tone}",
		f"Format: {req.format_type}",
		f"Language: {req.language or user.language or 'en'}",
		f"Topic: {req.topic}",
	]
	if user.brand_voice:
		desc.append(f"BrandVoice: {user.brand_voice[:400]}")
	if req.call_to_action:
		desc.append(f"CTA: {req.call_to_action}")
	return "\n".join(desc)


def _fallback_template(user, req: schemas.GenerateContentRequest) -> str:
	lines: List[str] = []
	lines.append(f"{req.topic}: Key insight for {user.industry or 'your industry'}.")
	lines.append("1) Context: why it matters")
	lines.append("2) Actionable step")
	lines.append("3) Metric to watch")
	if req.call_to_action:
		lines.append(req.call_to_action)
	return "\n".join(lines)


def _auto_hashtags(text: str, seed: List[str]) -> List[str]:
	base = {tag.lower().strip('#') for tag in seed}
	candidates = ["leadership", "careers", "ai", "product", "startups", "growth", "design", "engineering"]
	for w in candidates:
		if w in text.lower():
			base.add(w)
	return [f"#{t}" for t in list(base)[:6]]