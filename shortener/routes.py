from flask import Blueprint, abort, current_app, jsonify, redirect, render_template, request

from . import service
from .db import get_db

bp = Blueprint("shortener", __name__)


def short_url(code: str) -> str:
    base = current_app.config["BASE_URL"] or request.host_url.rstrip("/")
    return f"{base}/{code}"


@bp.route("/", methods=["GET", "POST"])
def index():
    db = get_db()
    created, error = None, None
    if request.method == "POST":
        try:
            created = service.create_link(
                db, request.form.get("url", ""), request.form.get("alias") or None
            )
        except service.ValidationError as exc:
            error = str(exc)
    return render_template(
        "index.html",
        created=created,
        error=error,
        links=service.recent_links(db),
        short_url=short_url,
        form=request.form,
    )


@bp.get("/<code>")
def follow(code: str):
    db = get_db()
    link = service.get_link(db, code)
    if link is None:
        abort(404)
    service.register_click(db, link, request.referrer)
    return redirect(link["url"], code=302)


@bp.get("/stats/<code>")
def stats(code: str):
    db = get_db()
    link = service.get_link(db, code)
    if link is None:
        abort(404)
    days = service.clicks_per_day(db, link["id"])
    max_day = max((d["total"] for d in days), default=0)
    return render_template("stats.html", link=link, days=days, max_day=max_day, short_url=short_url)


# --- JSON API ---------------------------------------------------------------


@bp.post("/api/links")
def api_create():
    data = request.get_json(silent=True) or {}
    try:
        link = service.create_link(get_db(), data.get("url", ""), data.get("alias"))
    except service.ValidationError as exc:
        return jsonify(error=str(exc)), 400
    return jsonify(code=link["code"], url=link["url"], short_url=short_url(link["code"])), 201


@bp.get("/api/links/<code>")
def api_get(code: str):
    link = service.get_link(get_db(), code)
    if link is None:
        return jsonify(error="not found"), 404
    return jsonify(dict(link))


@bp.app_errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404
