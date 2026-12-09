"""
Panda Image Scrapper - local web app.

Run:   python app.py
Open:  http://127.0.0.1:5000
"""

import io
import os
import shutil
import sys
import threading
import uuid
import zipfile

from flask import (
    Flask, abort, jsonify, render_template, request, send_file,
    send_from_directory,
)

import scraper


if getattr(sys, "frozen", False):
    _RESOURCE_DIR = sys._MEIPASS
else:
    _RESOURCE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(_RESOURCE_DIR, "templates"),
    static_folder=os.path.join(_RESOURCE_DIR, "static"),
)

jobs = {}                 # job_id -> ScrapeJob
login_state = {"logged_in": None, "logging_in": False}


def folder_path(folder_name):
    """Resolve a keyword folder, refusing anything outside Pinterest_Images."""
    path = os.path.realpath(os.path.join(scraper.OUTPUT_DIR, folder_name))
    if os.path.dirname(path) != os.path.realpath(scraper.OUTPUT_DIR):
        abort(404)
    if not os.path.isdir(path):
        abort(404)
    return path


# ==========================================
# PAGES
# ==========================================

@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = os.environ.get("PANDA_CORS_ORIGIN", "*")
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return response


@app.get("/api/health")
def health():
    return jsonify(ok=True)


@app.route("/")
def index():
    return render_template("index.html")


# ==========================================
# SEARCH JOBS
# ==========================================

@app.post("/api/search")
def start_search():
    data = request.get_json(force=True)
    keyword = (data.get("keyword") or "").strip()

    try:
        count = int(data.get("count") or 20)
    except ValueError:
        count = 20

    if not keyword:
        return jsonify(error="Enter a search keyword."), 400

    count = max(1, min(count, 500))

    if any(j.status in ("queued", "running") for j in jobs.values()):
        return jsonify(error="A search is already running. Wait or stop it first."), 409

    job = scraper.ScrapeJob(keyword, count)
    job_id = uuid.uuid4().hex[:8]
    jobs[job_id] = job

    def run():
        active = {j.folder_name for j in jobs.values() if j.status in ("queued", "running")}
        scraper.cleanup_old_images(active_folders=active)
        job.run()
        if job.logged_in is not None:
            login_state["logged_in"] = job.logged_in
        active = {j.folder_name for j in jobs.values() if j.status in ("queued", "running")}
        scraper.cleanup_old_images(active_folders=active)

    threading.Thread(target=run, daemon=True).start()

    return jsonify(job_id=job_id, folder=job.folder_name)


@app.get("/api/job/<job_id>")
def job_status(job_id):
    job = jobs.get(job_id) or abort(404)
    return jsonify(
        status=job.status,
        message=job.message,
        saved=job.saved,
        requested=job.image_count,
        folder=job.folder_name,
        logged_in=job.logged_in,
    )


@app.post("/api/job/<job_id>/stop")
def stop_job(job_id):
    job = jobs.get(job_id) or abort(404)
    job.stop_event.set()
    return jsonify(ok=True)


# ==========================================
# LOGIN
# ==========================================

@app.get("/api/login")
def get_login():
    return jsonify(login_state)


@app.post("/api/login")
def start_login():
    if login_state["logging_in"]:
        return jsonify(ok=True)

    if any(j.status in ("queued", "running") for j in jobs.values()):
        return jsonify(error="Wait for the current search to finish."), 409

    login_state["logging_in"] = True

    def run():
        try:
            login_state["logged_in"] = scraper.login_interactive()
        finally:
            login_state["logging_in"] = False

    threading.Thread(target=run, daemon=True).start()
    return jsonify(ok=True)


def search_running():
    return any(j.status in ("queued", "running") for j in jobs.values())


@app.post("/api/login/credentials")
def login_credentials():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not email or not password:
        env_email, env_password = scraper.get_env_credentials()
        email = email or env_email or ""
        password = password or env_password or ""

    if not email or not password:
        return jsonify(error="Enter your email and password (or set them in .env)."), 400

    if search_running():
        return jsonify(error="Wait for the current search to finish."), 409

    if login_state["logging_in"]:
        return jsonify(error="A sign-in is already in progress."), 409

    login_state["logging_in"] = True
    try:
        # Password is passed straight to the login form and not kept anywhere
        ok, message = scraper.login_with_credentials(email, password)
    finally:
        login_state["logging_in"] = False
        password = None

    if ok:
        login_state["logged_in"] = True
        return jsonify(ok=True, message=message)

    login_state["logged_in"] = False
    return jsonify(error=message), 401


@app.post("/api/logout")
def logout():
    if search_running() or login_state["logging_in"]:
        return jsonify(error="Wait for the current task to finish."), 409
    scraper.logout()
    login_state["logged_in"] = False
    return jsonify(ok=True)


def initial_login_check():
    try:
        scraper.cleanup_old_images()
        logged_in = scraper.check_login()
        if not logged_in:
            email, password = scraper.get_env_credentials()
            if email and password:
                login_state["logging_in"] = True
                try:
                    ok, _ = scraper.login_with_credentials(email, password)
                    logged_in = ok
                finally:
                    login_state["logging_in"] = False
        login_state["logged_in"] = logged_in
    except Exception:
        login_state["logged_in"] = None


# ==========================================
# LIBRARY / IMAGES
# ==========================================

@app.get("/api/folders")
def folders():
    return jsonify(scraper.list_keywords())


@app.get("/api/folders/<path:folder_name>")
def folder_images(folder_name):
    folder_path(folder_name)
    return jsonify(scraper.list_images(folder_name))


@app.delete("/api/folders/<path:folder_name>")
def delete_folder(folder_name):
    path = folder_path(folder_name)
    if any(j.folder_name == folder_name and j.status in ("queued", "running")
           for j in jobs.values()):
        return jsonify(error="A search is still running in this section."), 409
    shutil.rmtree(path)
    return jsonify(ok=True)


@app.delete("/images/<path:folder_name>/<filename>")
def delete_image(folder_name, filename):
    # The pin stays in the download history, so it won't be downloaded again
    path = os.path.realpath(os.path.join(folder_path(folder_name), filename))
    if os.path.dirname(path) != folder_path(folder_name) or not os.path.isfile(path):
        abort(404)
    os.remove(path)
    return jsonify(ok=True)


@app.get("/images/<path:folder_name>/<filename>")
def image_file(folder_name, filename):
    return send_from_directory(
        folder_path(folder_name),
        filename,
        as_attachment=request.args.get("download") == "1",
    )


@app.get("/zip/<path:folder_name>")
def download_zip(folder_name):
    path = folder_path(folder_name)

    # Only the requested files, or the whole folder
    wanted = request.args.get("files")
    files = scraper.list_images(folder_name)
    if wanted:
        wanted = set(wanted.split(","))
        files = [f for f in files if f in wanted]

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as archive:
        for name in files:
            archive.write(os.path.join(path, name), arcname=name)
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name=f"{folder_name}.zip",
    )


if __name__ == "__main__":
    host = os.environ.get("PANDA_HOST") or "127.0.0.1"
    port = int(os.environ.get("PANDA_PORT") or 5000)
    threading.Thread(target=initial_login_check, daemon=True).start()
    print(f"\nPanda Image Scrapper is running on http://{host}:{port}\n", flush=True)
    app.run(host=host, port=port, debug=False, threaded=True)
