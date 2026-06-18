from __future__ import annotations

import shutil
from pathlib import Path

from blog_site import create_app

OUTPUT_DIR = Path(__file__).resolve().parent / 'docs'


def _rewrite_static_html(rendered_html: str, slug: str | None = None) -> str:
    rewritten = rendered_html.replace('href="/static/', 'href="static/')
    rewritten = rewritten.replace('src="/static/', 'src="static/')
    rewritten = rewritten.replace('href="/about"', 'href="about.html"')
    rewritten = rewritten.replace('href="/tags"', 'href="tags.html"')
    rewritten = rewritten.replace('href="/search"', 'href="search.html"')
    rewritten = rewritten.replace('href="/"', 'href="index.html"')
    if slug:
        rewritten = rewritten.replace(f'href="/post/{slug}"', f'href="{slug}.html"')
    return rewritten


def build_site() -> None:
    app = create_app()
    output_dir = OUTPUT_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    routes = {
        'index.html': '/',
        'about.html': '/about',
        'tags.html': '/tags',
    }

    with app.app_context():
        for filename, route in routes.items():
            rendered = app.test_client().get(route).data.decode('utf-8')
            rendered = _rewrite_static_html(rendered)
            (output_dir / filename).write_text(rendered, encoding='utf-8')

        posts = app.config['POSTS']
        for post in posts:
            rendered = app.test_client().get(f"/post/{post['slug']}").data.decode('utf-8')
            rendered = _rewrite_static_html(rendered, post['slug'])
            (output_dir / f"{post['slug']}.html").write_text(rendered, encoding='utf-8')

        search_page = app.test_client().get('/search').data.decode('utf-8')
        (output_dir / 'search.html').write_text(_rewrite_static_html(search_page), encoding='utf-8')

    static_src = Path(__file__).resolve().parent / 'static'
    static_dst = output_dir / 'static'
    if static_dst.exists():
        shutil.rmtree(static_dst)
    shutil.copytree(static_src, static_dst)


if __name__ == '__main__':
    build_site()
    print(f'Generated static site in {OUTPUT_DIR}')
