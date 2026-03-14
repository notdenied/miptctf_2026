import os
import posixpath

from urllib.parse import urlparse, urlunparse, urlencode, parse_qsl

from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    url_for
)
from playwright.sync_api import sync_playwright


IS_PROD = os.environ.get("IS_PROD", "false").lower() == "true"
FLAG = os.environ.get("FLAG", "MIPT{test_flag}")
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret")

app = Flask(__name__)
app.secret_key = SECRET_KEY

NOTES = []


@app.context_processor
def inject_globals():
    return {
        "is_prod": IS_PROD,
        "app_port": 1337 if IS_PROD else 443
    }


@app.route("/", methods=["GET", "POST"])
def notes_index():
    error = None
    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        body = (request.form.get("body") or "").strip()
        if not title or not body:
            error = "Нужны и заголовок, и текст."
        else:
            NOTES.append({"title": title, "body": body})
            return redirect(url_for("notes_index"))

    return render_template("notes_index.html", notes=NOTES, error=error)


def _visit_with_bot(url: str) -> str:
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    if scheme not in {'http', 'https'} or parsed.port not in {443, 4443, None}:
        raise ValueError("only http/https on port 443/4443 is allowed")

    assert parsed.hostname, 'wrong host'
    host = parsed.hostname.lower()
    host = host.encode("idna").decode()
    port = parsed.port

    path = posixpath.normpath(parsed.path or '/')
    if parsed.path.endswith('/') and not path.endswith('/'):
        path += '/'

    query = urlencode(sorted(parse_qsl(parsed.query)), doseq=True)
    netloc = host
    if port:
        netloc += f":{port}"

    url = urlunparse((scheme, netloc, path, '', query, ''))
    print(f'visiting {url}...')

    with sync_playwright() as p:
        browser = p.firefox.launch(
            headless=True,
            firefox_user_prefs={
                "network.dns.native_https_query": True,
                "network.dns.native_https_query_in_automation": True
            }
        )
        ctx = browser.new_context(ignore_https_errors=True)
        page = ctx.new_page()
        page.goto(url, wait_until="networkidle", timeout=5000)
        content = page.content()
        page_url = page.url
        if urlparse(page_url).port not in {443, 4443, None}:
            return 'hack attempt detected (wrong port)!1'
        browser.close()

    return content


@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if IS_PROD:
        error = "Бот временно недоступен на проде!"
        return render_template("feedback.html", error=error, result_html="")

    error = None
    result_html = None
    if request.method == "POST":
        target = (request.form.get("url") or "").strip()
        if not target:
            error = "Укажите URL."
        else:
            try:
                result_html = _visit_with_bot(target)
            except Exception as e:
                error = f"Ошибка при посещении URL ботом: {e}"

    return render_template("feedback.html", error=error, result_html=result_html)


@app.route("/feedback/api", methods=["POST"])
def feedback_api():
    data = request.get_json(silent=True) or {}
    target = (data.get("url") or "").strip()
    if not target:
        return jsonify({"ok": False, "error": "url required"}), 400
    try:
        content = _visit_with_bot(target)
    except ValueError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception:
        return jsonify({"ok": False, "error": "internal error"}), 500
    return jsonify({"ok": True, "html": content})


# --- Admin Section ---


def admin_required(f):
    from functools import wraps

    @wraps(f)
    def decorated_function(*args, **kwargs):
        remote = request.headers.get('X-Forwarded-For', '')
        if remote != "127.0.0.1" and IS_PROD:
            return "Access denied (nonlocal request)", 403
        return f(*args, **kwargs)
    return decorated_function


@app.route("/admin")
@admin_required
def admin_index():
    return render_template("admin_index.html")


@app.route("/admin/users")
@admin_required
def admin_users():
    users = ["admin", "moderator", "bot", "guest"]
    return render_template("admin_users.html", users=users)


@app.route("/admin/system")
@admin_required
def admin_system():
    import psutil
    import platform
    health = {
        "cpu": psutil.cpu_percent(),
        "memory": psutil.virtual_memory().percent,
        "os": platform.system(),
        "uptime": "146%"
    }
    return render_template("admin_system.html", health=health)


@app.route("/admin/flag", methods=["GET", "POST"])
@admin_required
def get_flag():
    if not IS_PROD:
        return "Флаг доступен только в Prod-окружении!", 403

    if request.method == 'GET':
        return 'Используйте POST'

    return FLAG


if __name__ == "__main__":
    port = int(os.environ.get("APP_PORT", 8000))
    app.run(host="0.0.0.0", port=port, threaded=True)
