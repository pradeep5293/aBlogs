from typing import List, Dict
from duckduckgo_search import DDGS


def research_trends(query: str, max_results: int = 5) -> List[Dict[str, str]]:
	results: List[Dict[str, str]] = []
	with DDGS() as ddgs:
		for r in ddgs.text(query, max_results=max_results, safesearch="moderate"):
			results.append({
				"title": r.get("title", ""),
				"href": r.get("href", ""),
				"body": r.get("body", ""),
			})
	return results