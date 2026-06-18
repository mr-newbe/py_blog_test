from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import markdown

BASE_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = BASE_DIR / 'content'
POSTS_DIR = CONTENT_DIR / 'posts'
SITE_FILE = CONTENT_DIR / 'site.json'

DEFAULT_SITE = {
    'title': 'My Python Blog',
    'subtitle': 'Flask와 Jinja2로 만든 가벼운 블로그',
    'description': '로컬에서 자유롭게 커스텀하고 GitHub Pages로 내보낼 수 있는 블로그',
    'accent_color': '#7c3aed',
    'hero': {
        'headline': '개발 기록과 아이디어를 정리하는 공간',
        'text': 'Markdown 포스트를 추가하면 로컬 블로그와 정적 HTML 내보내기가 동시에 갱신됩니다.',
    },
    'about': {
        'title': 'About this blog',
        'body': '이 블로그는 Flask, Jinja2, Markdown 기반으로 구성된 커스텀 가능한 예제입니다.',
    },
    'profile': {
        'name': '개발자 이름',
        'role': 'Python Developer · Full Stack',
        'bio': 'Flask와 Jinja2로 웹을 만드는 것을 좋아합니다.',
        'avatar': 'https://api.dicebear.com/7.x/pixel-art/svg?seed=custom-blog',
        'social': [
            {'name': 'GitHub', 'url': 'https://github.com', 'icon': 'github'},
            {'name': 'Email', 'url': 'mailto:hello@example.com', 'icon': 'mail'},
        ],
    },
}


def load_site_config() -> dict[str, Any]:
    if SITE_FILE.exists():
        import json

        with SITE_FILE.open('r', encoding='utf-8') as handle:
            site = json.load(handle)
        merged = DEFAULT_SITE | site
        merged['hero'] = DEFAULT_SITE['hero'] | site.get('hero', {})
        merged['about'] = DEFAULT_SITE['about'] | site.get('about', {})
        merged['profile'] = DEFAULT_SITE['profile'] | site.get('profile', {})
        return merged
    return DEFAULT_SITE.copy()


def _parse_front_matter(raw_text: str) -> tuple[dict[str, Any], str]:
    if not raw_text.startswith('---\n'):
        return {}, raw_text

    parts = raw_text.split('---\n', 2)
    if len(parts) < 3:
        return {}, raw_text

    _, header_text, body_text = parts
    metadata: dict[str, Any] = {}
    for line in header_text.splitlines():
        if ':' not in line:
            continue
        key, value = line.split(':', 1)
        key = key.strip()
        value = value.strip()
        if key == 'tags':
            metadata[key] = [item.strip() for item in value.split(',') if item.strip()]
        else:
            metadata[key] = value
    return metadata, body_text.lstrip()


def _markdown_to_html(body_text: str) -> str:
    return markdown.markdown(
        body_text,
        extensions=['extra', 'fenced_code', 'tables', 'smarty'],
        output_format='html5',
    )


def load_posts() -> list[dict[str, Any]]:
    posts: list[dict[str, Any]] = []
    for path in sorted(POSTS_DIR.glob('*.md')):
        raw_text = path.read_text(encoding='utf-8')
        metadata, body_text = _parse_front_matter(raw_text)
        slug = metadata.get('slug') or path.stem
        tags = metadata.get('tags', [])
        if isinstance(tags, str):
            tags = [tag.strip() for tag in tags.split(',') if tag.strip()]

        post = {
            'slug': slug,
            'title': metadata.get('title', slug.replace('-', ' ').title()),
            'date': metadata.get('date', '2026-06-05'),
            'summary': metadata.get('summary', body_text.strip().splitlines()[0] if body_text.strip() else ''),
            'tags': tags,
            'content': _markdown_to_html(body_text),
        }
        posts.append(post)

    def sort_key(item: dict[str, Any]) -> datetime:
        return datetime.fromisoformat(item['date'])

    posts.sort(key=sort_key, reverse=True)
    return posts


def _build_front_matter(metadata: dict[str, Any]) -> str:
    lines = ['---']
    for key in ['title', 'slug', 'date', 'summary', 'tags']:
        value = metadata.get(key)
        if value is not None:
            if isinstance(value, list):
                value = ', '.join(value)
            lines.append(f'{key}: {value}')
    lines.append('---')
    return '\n'.join(lines)


def save_post(title: str, slug: str, content_text: str, tags: list[str], date: str | None = None) -> dict[str, Any]:
    """새로운 포스트를 저장하거나 기존 포스트를 덮어씁니다.
    
    TODO: 다음을 구현하세요.
    1. POSTS_DIR 폴더가 없으면 생성
    2. date가 None이면 현재 날짜를 'YYYY-MM-DD' 형식으로 설정
    3. summary는 content_text의 첫 줄 (또는 빈 문자열)
    4. metadata 딕셔너리 생성: title, slug, date, summary, tags
    5. _build_front_matter() 호출해서 front matter 생성
    6. full_content = front_matter + '\n\n' + content_text
    7. POSTS_DIR / '{slug}.md' 파일에 저장
    8. 저장된 포스트를 딕셔너리로 반환 (slug, title, date, summary, tags, content)
    """
    pass


def delete_post(slug: str) -> bool:
    """포스트를 삭제합니다.
    
    TODO: 다음을 구현하세요.
    1. POSTS_DIR / '{slug}.md' 경로 구성
    2. 파일이 존재하면 삭제하고 True 반환
    3. 파일이 없으면 False 반환
    """
    pass


def get_post_raw(slug: str) -> dict[str, Any] | None:
    """포스트의 원본 마크다운과 메타데이터를 반환합니다.
    
    TODO: 다음을 구현하세요.
    1. POSTS_DIR / '{slug}.md' 경로 구성
    2. 파일이 없으면 None 반환
    3. 파일 내용 읽기 (UTF-8)
    4. _parse_front_matter() 호출해서 metadata와 body_text 추출
    5. 다음을 포함한 딕셔너리 반환:
       - title (metadata에서, 기본값: slug를 공백으로 변환)
       - slug
       - date (metadata에서, 기본값: '2026-06-05')
       - tags (metadata에서, 기본값: [])
       - content (body_text)
    """
    pass
