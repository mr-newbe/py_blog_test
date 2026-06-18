from __future__ import annotations

from collections import defaultdict
from typing import Any


def build_tag_index(posts: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    tag_index: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for post in posts:
        for tag in post.get('tags', []):
            tag_index[tag].append(post)
    return dict(tag_index)


def search_posts(posts: list[dict[str, Any]], query: str) -> list[dict[str, Any]]:
    query_lower = query.lower()
    results: list[dict[str, Any]] = []
    for post in posts:
        haystack = ' '.join([post['title'], post['summary'], ' '.join(post.get('tags', []))]).lower()
        if query_lower in haystack:
            results.append(post)
    return results
