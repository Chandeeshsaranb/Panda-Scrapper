"""
Pinterest image collector - reusable core used by the web app (app.py).

Same behaviour as img.py:
  * one download per pin (all sizes of a pin share an ID)
  * download history per keyword, so re-runs never repeat images
  * tries the full-size /originals/ file first
  * upscales images smaller than MIN_WIDTH x MIN_HEIGHT
  * uses a saved browser profile so the Pinterest login persists
"""

import os
import re
import hashlib
import threading
from io import BytesIO
from urllib.parse import quote, urlparse

import requests
from PIL import Image
from playwright.sync_api import sync_playwright


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("PANDA_DATA_DIR") or BASE_DIR
OUTPUT_DIR = os.path.join(DATA_DIR, "Pinterest_Images")
PROFILE_DIR = os.path.join(DATA_DIR, "browser_profile")

MIN_WIDTH = 600
MIN_HEIGHT = 400

# Run the search browser hidden. Logging in always opens a visible window.
HEADLESS = True

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

IMAGE_EXTENSIONS = ("jpg", "png", "webp", "gif", "avif", "bmp")

# The browser profile can only be opened by one browser at a time
browser_lock = threading.Lock()


# ==========================================
# HELPERS
# ==========================================

def safe_folder_name(keyword):
    return re.sub(r'[<>:"/\\|?*]', "_", keyword).strip()


def get_image_id(image_url):
    """
    Pinterest serves the same image at several sizes, e.g.
    /236x/ab/cd/ef/<id>.jpg, /736x/ab/cd/ef/<id>.jpg, /originals/ab/cd/ef/<id>.jpg
    The final filename (without extension) is identical across sizes.
    """
    name = os.path.basename(urlparse(image_url).path)
    return os.path.splitext(name)[0].lower()


def is_logged_in(context):
    # Pinterest sets _auth=1 for logged-in users
    return any(
        c["name"] == "_auth" and c["value"] == "1"
        for c in context.cookies("https://www.pinterest.com")
    )


def open_browser(p, headless):
    os.makedirs(PROFILE_DIR, exist_ok=True)
    launch_kwargs = dict(
        headless=headless,
        user_agent=USER_AGENT,
        viewport={"width": 1400, "height": 1000},
    )
    try:
        context = p.chromium.launch_persistent_context(PROFILE_DIR, **launch_kwargs)
    except Exception:
        # Fallback to system Edge or Chrome if bundled Playwright Chromium is unavailable
        context = None
        for channel in ("msedge", "chrome"):
            try:
                context = p.chromium.launch_persistent_context(
                    PROFILE_DIR, channel=channel, **launch_kwargs
                )
                break
            except Exception:
                continue
        if context is None:
            raise
    page = context.pages[0] if context.pages else context.new_page()
    return context, page


def check_login():
    """Open the saved profile briefly and report whether it is logged in."""
    with browser_lock:
        with sync_playwright() as p:
            context, _ = open_browser(p, headless=True)
            try:
                return is_logged_in(context)
            finally:
                context.close()


def login_interactive(timeout_seconds=300):
    """
    Open a visible browser on the Pinterest login page and wait until the
    user has logged in (or the timeout passes). The login is saved in the
    browser profile for future searches.
    """
    with browser_lock:
        with sync_playwright() as p:
            context, page = open_browser(p, headless=False)
            try:
                page.goto(
                    "https://www.pinterest.com/login/",
                    wait_until="domcontentloaded",
                    timeout=60000,
                )
                for _ in range(timeout_seconds):
                    if is_logged_in(context):
                        page.wait_for_timeout(2000)
                        return True
                    page.wait_for_timeout(1000)
                return False
            finally:
                context.close()


def login_with_credentials(email, password, timeout_seconds=40):
    """
    Log in by filling the site's login form in a hidden browser.
    The password is only typed into the login form - it is never stored.
    The resulting session is saved in the browser profile.

    Returns (success, message).
    """
    with browser_lock:
        with sync_playwright() as p:
            context, page = open_browser(p, headless=HEADLESS)
            try:
                if is_logged_in(context):
                    return True, "Already connected."

                page.goto(
                    "https://www.pinterest.com/login/",
                    wait_until="domcontentloaded",
                    timeout=60000,
                )

                page.wait_for_selector("#email", timeout=20000)

                # Visible plain text on the login page (titles, hints...).
                # After submitting, any NEW text that appears is the error.
                form_texts_js = """() => [...document.body.querySelectorAll('*')]
                    .filter(el => !['STYLE', 'SCRIPT', 'NOSCRIPT'].includes(el.tagName)
                        && !el.closest('a, button')
                        && el.offsetParent !== null
                        && el.childNodes.length === 1
                        && el.firstChild.nodeType === Node.TEXT_NODE)
                    .map(el => el.innerText.trim())
                    .filter(t => t.length > 10)"""

                texts_before = set(page.evaluate(form_texts_js))

                page.fill("#email", email)
                page.fill("#password", password)
                page.click("button[type=submit]")

                for _ in range(timeout_seconds):
                    page.wait_for_timeout(1000)

                    if is_logged_in(context):
                        page.wait_for_timeout(2000)
                        return True, "Account connected."

                    # Login page now showing an error under the fields?
                    try:
                        new_texts = [
                            t for t in page.evaluate(form_texts_js)
                            if t not in texts_before
                        ]
                    except Exception:
                        new_texts = []   # page navigating

                    if new_texts:
                        return False, new_texts[0]

                return False, (
                    "Couldn't sign in. Check your email and password. If your "
                    "account uses 2-step verification or asks you to confirm it's "
                    "you, use 'Sign in with a browser window' instead."
                )

            except Exception as error:
                return False, f"Sign-in failed: {error}"

            finally:
                context.close()


def logout():
    """Forget the saved session (clears the browser profile's cookies)."""
    with browser_lock:
        with sync_playwright() as p:
            context, _ = open_browser(p, headless=True)
            try:
                context.clear_cookies()
            finally:
                context.close()


def get_image_candidates(page):
    """Return [(image_id, [urls largest first])] for pins on the page, in search order."""

    image_data = page.evaluate("""
        () => {
            let elements = Array.from(document.querySelectorAll('[data-test-id="pin"] img'));
            if (!elements.length) {
                elements = Array.from(document.querySelectorAll('img'));
            }
            const items = elements
                .map(img => {
                    const r = img.getBoundingClientRect();
                    return {
                        src: img.currentSrc || img.src,
                        srcset: img.srcset,
                        top: Math.round(r.top + window.scrollY),
                        left: Math.round(r.left + window.scrollX),
                        width: r.width,
                        height: r.height,
                    };
                })
                .filter(item => item.width >= 100 && item.height >= 100);

            items.sort((a, b) => (a.top - b.top) || (a.left - b.left));
            return items;
        }
    """)

    groups = {}

    for item in image_data:

        candidates = []

        for part in (item.get("srcset") or "").split(","):
            pieces = part.strip().split()
            if not pieces:
                continue

            descriptor = pieces[1] if len(pieces) > 1 else "1x"
            score = 0
            try:
                if descriptor.endswith("w"):
                    score = int(descriptor[:-1])
                elif descriptor.endswith("x"):
                    score = float(descriptor[:-1]) * 1000
            except ValueError:
                pass

            candidates.append((score, pieces[0]))

        if item.get("src"):
            candidates.append((0, item["src"]))

        for score, image_url in candidates:
            parsed = urlparse(image_url)
            if parsed.hostname != "i.pinimg.com":
                continue

            # Skip profile pictures (e.g. /75x75_RS/...)
            size_folder = parsed.path.lstrip("/").split("/")[0]
            if size_folder.endswith("_RS"):
                continue

            image_id = get_image_id(image_url)
            if image_id:
                groups.setdefault(image_id, []).append((score, image_url))

    result = []

    for image_id, variants in groups.items():
        variants.sort(key=lambda v: v[0], reverse=True)

        urls = []

        # Try the full-size file first
        sample = urlparse(variants[0][1])
        parts = sample.path.lstrip("/").split("/")
        if len(parts) > 1 and parts[0] != "originals":
            parts[0] = "originals"
            urls.append(f"{sample.scheme}://{sample.hostname}/" + "/".join(parts))

        for _, image_url in variants:
            if image_url not in urls:
                urls.append(image_url)

        result.append((image_id, urls))

    return result


# ==========================================
# SCRAPE JOB
# ==========================================

class ScrapeJob:
    """
    One search. Runs in a background thread; the web app reads
    .status / .saved / .message to show progress.
    """

    def __init__(self, keyword, image_count):
        self.keyword = keyword
        self.image_count = image_count
        self.folder_name = safe_folder_name(keyword)
        self.folder = os.path.join(OUTPUT_DIR, self.folder_name)

        self.status = "queued"      # queued | running | done | stopped | error
        self.message = "Waiting to start..."
        self.saved = []             # filenames saved by this job
        self.logged_in = None
        self.stop_event = threading.Event()

        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": USER_AGENT,
            "Referer": "https://www.pinterest.com/",
        })

        self.downloaded_hashes = set()
        self.seen_image_ids = set()
        self.file_number = 0
        self.history_file = os.path.join(self.folder, ".downloaded_ids.txt")

    # ---------- history ----------

    def load_history(self):
        os.makedirs(self.folder, exist_ok=True)

        if os.path.exists(self.history_file):
            with open(self.history_file, "r", encoding="utf-8") as file:
                self.seen_image_ids.update(
                    line.strip() for line in file if line.strip()
                )

        for name in os.listdir(self.folder):
            path = os.path.join(self.folder, name)
            if not os.path.isfile(path) or name.startswith("."):
                continue

            with open(path, "rb") as file:
                self.downloaded_hashes.add(hashlib.sha256(file.read()).hexdigest())

            match = re.match(r"image_(\d+)\.", name)
            if match:
                self.file_number = max(self.file_number, int(match.group(1)))

    def remember_image_id(self, image_id):
        self.seen_image_ids.add(image_id)
        with open(self.history_file, "a", encoding="utf-8") as file:
            file.write(image_id + "\n")

    # ---------- download ----------

    def download_image(self, image_url):
        try:
            response = self.session.get(image_url, timeout=30)
            response.raise_for_status()
        except requests.RequestException:
            return False

        if not response.headers.get("Content-Type", "").lower().startswith("image/"):
            return False

        image_bytes = response.content

        try:
            image = Image.open(BytesIO(image_bytes))
            image.load()
        except Exception:
            return False

        image_hash = hashlib.sha256(image_bytes).hexdigest()
        if image_hash in self.downloaded_hashes:
            return False

        extension = (image.format or "").lower()
        if extension == "jpeg":
            extension = "jpg"
        if extension not in IMAGE_EXTENSIONS:
            return False

        width, height = image.size

        # Upscale small images to at least MIN_WIDTH x MIN_HEIGHT
        if width < MIN_WIDTH or height < MIN_HEIGHT:
            scale = max(MIN_WIDTH / width, MIN_HEIGHT / height)
            new_size = (round(width * scale), round(height * scale))
            resized = image.resize(new_size, Image.LANCZOS)

            buffer = BytesIO()
            if resized.mode in ("RGBA", "LA", "P"):
                resized.save(buffer, format="PNG")
                extension = "png"
            else:
                resized.convert("RGB").save(buffer, format="JPEG", quality=95)
                extension = "jpg"
            image_bytes = buffer.getvalue()

        self.file_number += 1
        filename = f"image_{self.file_number}.{extension}"

        with open(os.path.join(self.folder, filename), "wb") as file:
            file.write(image_bytes)

        self.downloaded_hashes.add(image_hash)
        self.saved.append(filename)
        self.message = f"Saved {len(self.saved)} of {self.image_count}"
        return True

    # ---------- main ----------

    def run(self):
        try:
            self.load_history()

            self.status = "running"
            self.message = "Waiting for the browser..."

            with browser_lock, sync_playwright() as p:
                context, page = open_browser(p, headless=HEADLESS)
                try:
                    self._collect(context, page)
                finally:
                    context.close()

            if self.status == "running":
                self.status = "done"

        except Exception as error:
            self.status = "error"
            self.message = f"Error: {error}"

    def _collect(self, context, page):
        self.message = "Opening search..."

        page.goto(
            "https://www.pinterest.com/search/pins/?q=" + quote(self.keyword),
            wait_until="domcontentloaded",
            timeout=60000,
        )
        page.wait_for_timeout(5000)

        self.logged_in = is_logged_in(context)

        for cookie in context.cookies():
            self.session.cookies.set(
                cookie["name"], cookie["value"], domain=cookie.get("domain")
            )

        self.message = "Collecting images..."
        no_new_images = 0

        while len(self.saved) < self.image_count:

            if self.stop_event.is_set():
                self.status = "stopped"
                self.message = f"Stopped - saved {len(self.saved)} images."
                return

            new_images = 0

            for image_id, urls in get_image_candidates(page):

                if len(self.saved) >= self.image_count or self.stop_event.is_set():
                    break

                if image_id in self.seen_image_ids:
                    continue

                for image_url in urls:
                    if self.download_image(image_url):
                        new_images += 1
                        break

                self.remember_image_id(image_id)

            if len(self.saved) >= self.image_count:
                break

            no_new_images = 0 if new_images else no_new_images + 1

            if no_new_images >= 15:
                if self.logged_in:
                    self.message = (
                        f"No more results found - saved "
                        f"{len(self.saved)} of {self.image_count}."
                    )
                else:
                    self.message = (
                        f"Results stopped at {len(self.saved)} images because "
                        f"your account is not connected. Click 'Connect account' "
                        f"and search again to get more."
                    )
                self.status = "done"
                return

            page.mouse.move(700, 500)

            if no_new_images >= 3:
                page.mouse.wheel(0, 4000)
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                page.wait_for_timeout(4000)
            else:
                page.mouse.wheel(0, 700)
                page.wait_for_timeout(2500)

        self.message = f"Done - saved {len(self.saved)} new images."


# ==========================================
# LIBRARY (already downloaded images)
# ==========================================

def list_keywords():
    """[{name, count}] for every keyword folder, newest first."""
    if not os.path.isdir(OUTPUT_DIR):
        return []

    result = []
    for name in os.listdir(OUTPUT_DIR):
        path = os.path.join(OUTPUT_DIR, name)
        if os.path.isdir(path):
            files = list_images(name)
            result.append({
                "name": name,
                "count": len(files),
                "cover": files[-1] if files else None,
                "modified": os.path.getmtime(path),
            })

    result.sort(key=lambda k: k["modified"], reverse=True)
    return result


def list_images(folder_name):
    """Image filenames in a keyword folder, in download order."""
    path = os.path.join(OUTPUT_DIR, folder_name)
    if not os.path.isdir(path):
        return []

    files = [
        f for f in os.listdir(path)
        if not f.startswith(".")
        and f.rsplit(".", 1)[-1].lower() in IMAGE_EXTENSIONS
    ]

    def number(name):
        match = re.match(r"image_(\d+)\.", name)
        return int(match.group(1)) if match else 0

    return sorted(files, key=number)
