from flask import Flask, abort, render_template, request, redirect, url_for

from .content import load_posts, load_site_config, save_post, delete_post, get_post_raw
from .utils import build_tag_index, search_posts


def create_app() -> Flask:
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    site_config = load_site_config()
    posts = load_posts()
    tag_index = build_tag_index(posts)

    app.config['SITE_CONFIG'] = site_config
    app.config['POSTS'] = posts
    app.config['TAG_INDEX'] = tag_index

    @app.context_processor
    def inject_globals():
        return {
            'site': site_config,
            'all_posts': posts,
            'all_tags': tag_index,
        }

    @app.route('/')
    def index():
        return render_template(
            'index.html',
            page_title=site_config['title'],
            posts=posts,
            hero=site_config['hero'],
        )

    @app.route('/post/<slug>')
    def post_detail(slug: str):
        post = next((item for item in posts if item['slug'] == slug), None)
        if post is None:
            abort(404)

        post_tags = [tag for tag in post['tags'] if tag in tag_index]
        related_posts = [
            item for item in posts
            if item['slug'] != slug and set(item['tags']).intersection(post['tags'])
        ][:3]

        return render_template(
            'post.html',
            page_title=f"{post['title']} · {site_config['title']}",
            post=post,
            related_posts=related_posts,
            post_tags=post_tags,
        )

    @app.route('/about')
    def about():
        return render_template(
            'about.html',
            page_title=f"About · {site_config['title']}",
            about=site_config['about'],
        )

    @app.route('/tags')
    def tags():
        return render_template(
            'tags.html',
            page_title=f"Tags · {site_config['title']}",
            tag_index=tag_index,
        )

    @app.route('/search')
    def search():
        query = request.args.get('q', '').strip()
        results = search_posts(posts, query) if query else []
        return render_template(
            'search.html',
            page_title=f"Search · {site_config['title']}",
            query=query,
            results=results,
        )

    @app.route('/admin')
    def admin_posts():
        """관리 페이지: 모든 포스트 목록
        
        TODO: 다음을 구현하세요.
        1. load_posts()를 호출해서 현재 모든 포스트 로드
        2. 'admin-posts.html' 템플릿 렌더링
        3. page_title: "Admin · {site_config['title']}"
        4. posts: 로드한 포스트 목록
        """
        pass

    @app.route('/admin/create', methods=['GET', 'POST'])
    def admin_create():
        """새 포스트 작성
        
        TODO: 다음을 구현하세요.
        POST 요청 처리:
        1. request.form에서 title, slug, content, tags, date 추출 (공백 제거)
        2. title, slug, content 중 비어있으면 에러 메시지와 함께 템플릿 반환
        3. tags를 쉼표로 분리해서 리스트로 변환 (빈 문자열 제외)
        4. save_post() 호출해서 포스트 저장
        5. admin_posts()로 리다이렉트
        
        GET 요청 처리:
        1. 'admin-editor.html' 템플릿 렌더링
        2. post=None으로 전달 (새 포스트)
        """
        pass

    @app.route('/admin/edit/<slug>', methods=['GET', 'POST'])
    def admin_edit(slug: str):
        """포스트 편집
        
        TODO: 다음을 구현하세요.
        시작:
        1. get_post_raw(slug)로 기존 포스트 로드
        2. 없으면 404 에러 (abort(404))
        
        POST 요청 처리:
        1. request.form에서 title, slug(new_slug), content, tags, date 추출
        2. 유효성 검사: title, new_slug, content 필수
        3. slug가 변경되면 delete_post(slug) 호출해서 기존 파일 삭제
        4. tags 처리: 쉼표로 분리해서 리스트 변환
        5. save_post()로 새로운 내용 저장
        6. admin_posts()로 리다이렉트
        
        GET 요청 처리:
        1. 'admin-editor.html' 템플릿 렌더링
        2. post=post_raw로 전달
        """
        pass

    @app.route('/admin/delete/<slug>', methods=['POST'])
    def admin_delete(slug: str):
        """포스트 삭제
        
        TODO: 다음을 구현하세요.
        1. delete_post(slug) 호출
        2. admin_posts()로 리다이렉트
        """
        pass

    @app.errorhandler(404)
    def not_found(_error):
        return render_template('404.html', page_title='404'), 404

    return app
