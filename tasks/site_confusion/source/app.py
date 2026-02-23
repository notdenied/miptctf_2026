import os
import posixpath
import threading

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


FLAG = os.environ.get("FLAG", "MIPT{test_flag}")
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret")

# -----------------------------

notes_app = Flask(__name__)
notes_app.secret_key = SECRET_KEY

NOTES = []


@notes_app.route("/", methods=["GET", "POST"])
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
    if scheme not in {'http', 'https'} and parsed.port not in {443, 4443, None}:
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
            return 'hack attempt detected!1'
        browser.close()

    return content


@notes_app.route("/feedback", methods=["GET", "POST"])
def feedback():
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

    return render_template(
        "feedback.html",
        error=error,
        result_html=result_html,
    )


@notes_app.route("/feedback/api", methods=["POST"])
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


# -----------------------------


admin_app = Flask(__name__)


@admin_app.before_request
def admin_ip_check():
    remote = request.headers.get('X-Forwarded-For', '')
    if remote != "127.0.0.1":
        return (
            "<h1>Access denied</h1><p>Админка доступна только с 127.0.0.1.</p>",
            403,
            {"Content-Type": "text/html; charset=utf-8"},
        )


@admin_app.route("/")
def admin_index():
    return "<h1>Admin panel</h1><a href='/getflag'>Получить флаг</a>"


@admin_app.route("/get_flag", methods=["GET", "POST"])
def get_flag():
    if request.method == 'GET':
        return 'send a post to get the flag'

    return FLAG


# -----------------------------


def run_notes():
    notes_app.run(host="0.0.0.0", port=8000, threaded=True)  # nginx 443


def run_admin():
    admin_app.run(host="0.0.0.0", port=8001, threaded=True)  # nginx 1337


if __name__ == "__main__":
    t = threading.Thread(target=run_notes, daemon=True)
    t.start()
    run_admin()
