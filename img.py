
# import os
# import re
# import time
# import requests
# from urllib.parse import quote, urlparse
# from playwright.sync_api import sync_playwright

# # ==========================================
# # 1. GET USER INPUT
# # ==========================================

# keyword = input("Enter Pinterest search keyword: ").strip()

# if not keyword:
#     print("Please enter a keyword.")
#     raise SystemExit

# while True:
#     try:
#         image_count = int(
#             input("How many images do you want to collect? ")
#         )
#         if image_count > 0:
#             break
#         print("Enter a number greater than zero.")
#     except ValueError:
#         print("Please enter a valid number.")

# # ==========================================
# # 2. CREATE OUTPUT FOLDER
# # ==========================================

# safe_keyword = re.sub(r'[<>:"/\\|?*]', "_", keyword)

# folder = os.path.join(
#     os.getcwd(),
#     "Pinterest_Images",
#     safe_keyword
# )

# os.makedirs(folder, exist_ok=True)

# print("\nPinterest Image Collector")
# print("=========================")
# print("Keyword:", keyword)
# print("Target:", image_count)
# print("Folder:", folder)

# # ==========================================
# # 3. SETUP DOWNLOAD SESSION
# # ==========================================

# session = requests.Session()

# session.headers.update({
#     "User-Agent": (
#         "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
#         "AppleWebKit/537.36 (KHTML, like Gecko) "
#         "Chrome/131.0.0.0 Safari/537.36"
#     ),
#     "Referer": "https://www.pinterest.com/"
# })

# downloaded_urls = set()
# downloaded_count = 0

# # ==========================================
# # 4. DOWNLOAD IMAGE FUNCTION
# # ==========================================

# def download_image(image_url):

#     global downloaded_count

#     if image_url in downloaded_urls:
#         return False

#     try:
#         response = session.get(
#             image_url,
#             timeout=20
#         )

#         response.raise_for_status()

#         content_type = response.headers.get(
#             "Content-Type", ""
#         ).lower()

#         if not content_type.startswith("image/"):
#             return False

#         extension = content_type.split("/")[-1]
#         extension = extension.split(";")[0]

#         extensions = {
#             "jpeg": "jpg",
#             "png": "png",
#             "webp": "webp",
#             "gif": "gif",
#             "avif": "avif"
#         }

#         extension = extensions.get(extension, "jpg")

#         downloaded_count += 1

#         filename = (
#             f"image_{downloaded_count}.{extension}"
#         )

#         filepath = os.path.join(folder, filename)

#         with open(filepath, "wb") as file:
#             file.write(response.content)

#         downloaded_urls.add(image_url)

#         print(
#             f"[{downloaded_count}/{image_count}] "
#             f"Downloaded: {filename}"
#         )

#         return True

#     except requests.RequestException as error:
#         print("Download failed:", error)
#         return False


# # ==========================================
# # 5. OPEN PINTEREST
# # ==========================================

# try:

#     with sync_playwright() as p:

#         browser = p.chromium.launch(
#             headless=False
#         )

#         page = browser.new_page(
#             viewport={
#                 "width": 1400,
#                 "height": 1000
#             }
#         )

#         search_url = (
#             "https://www.pinterest.com/search/pins/?q="
#             + quote(keyword)
#         )

#         print("\nOpening Pinterest...")

#         page.goto(
#             search_url,
#             wait_until="domcontentloaded",
#             timeout=60000
#         )

#         page.wait_for_timeout(5000)

#         print("\nPinterest search opened.")
#         print("If Pinterest asks you to log in,")
#         print("log in normally in the browser.")
#         print("Do not bypass any CAPTCHA or access restriction.")

#         input(
#             "\nWhen search results are visible, "
#             "press ENTER here to start collecting: "
#         )

#         # ==================================
#         # 6. COLLECT VISIBLE IMAGE URLS
#         # ==================================

#         print("\nStarting image collection...\n")

#         no_new_images = 0

#         for scroll_number in range(100):

#             if downloaded_count >= image_count:
#                 break

#             # Get image URLs currently displayed
#             image_urls = page.locator("img").evaluate_all(
#                 """elements => elements.map(img => ({
#                     src: img.currentSrc || img.src,
#                     srcset: img.srcset
#                 }))"""
#             )

#             new_images = 0

#             for item in image_urls:

#                 if downloaded_count >= image_count:
#                     break

#                 candidates = []

#                 src = item.get("src", "")

#                 if src:
#                     candidates.append(src)

#                 # Also inspect browser-provided srcset URLs
#                 srcset = item.get("srcset", "")

#                 if srcset:
#                     for part in srcset.split(","):
#                         candidate = part.strip().split(" ")[0]
#                         if candidate:
#                             candidates.append(candidate)

#                 for image_url in candidates:

#                     parsed = urlparse(image_url)

#                     # Only collect Pinterest-hosted images
#                     if parsed.hostname != "i.pinimg.com":
#                         continue

#                     if image_url in downloaded_urls:
#                         continue

#                     if download_image(image_url):
#                         new_images += 1
#                         break

#             if new_images == 0:
#                 no_new_images += 1
#             else:
#                 no_new_images = 0

#             if no_new_images >= 5:
#                 print("\nNo more new accessible images found.")
#                 break

#             # Scroll to load more search results
#             page.evaluate(
#                 "window.scrollBy(0, 900)"
#             )

#             page.wait_for_timeout(1800)

#         # ==================================
#         # 7. FINISH
#         # ==================================

#         print("\n==========================")
#         print("IMAGE COLLECTION FINISHED")
#         print("==========================")

#         print("Keyword:", keyword)
#         print("Requested:", image_count)
#         print("Downloaded:", downloaded_count)
#         print("Saved folder:", folder)

#         browser.close()

# except Exception as error:

#     print("\nSomething went wrong:")
#     print(error)

# print("\nProgram completed.")




import os
import re
import time
import hashlib
import requests

from io import BytesIO
from urllib.parse import quote, urlparse
from playwright.sync_api import sync_playwright
from PIL import Image

import image_filters


# ==========================================
# 1. USER INPUT
# ==========================================

keyword = input("Enter jewelry search keyword: ").strip()

if not keyword:
    print("Keyword cannot be empty.")
    raise SystemExit

while True:
    try:
        image_count = int(
            input("How many images do you want to collect? ")
        )

        if image_count > 0:
            break

        print("Enter a number greater than zero.")

    except ValueError:
        print("Enter a valid number.")


# ==========================================
# 2. IMAGE SETTINGS
# ==========================================

MIN_WIDTH = 600
MIN_HEIGHT = 400

safe_keyword = re.sub(
    r'[<>:"/\\|?*]',
    "_",
    keyword
)

folder = os.path.join(
    os.getcwd(),
    "Pinterest_Images",
    safe_keyword
)

os.makedirs(folder, exist_ok=True)

print("\n================================")
print("PANDA IMAGE SCRAPPER")
print("================================")
print("Keyword:", keyword)
print("Searching for:", image_filters.jewelry_query(keyword))
print("Target images:", image_count)
print("Minimum width:", MIN_WIDTH)
print("Minimum height:", MIN_HEIGHT)
print("Save location:", folder)


# ==========================================
# 3. DOWNLOAD SESSION
# ==========================================

session = requests.Session()

session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": "https://www.pinterest.com/"
})

downloaded_hashes = set()
seen_image_ids = set()
downloaded_count = 0
rejected_count = 0

# File that remembers which Pinterest images were already handled,
# so re-running the script for the same keyword skips them
history_file = os.path.join(folder, ".downloaded_ids.txt")


def get_image_id(image_url):
    """
    Pinterest serves the same image at several sizes, e.g.
    /236x/ab/cd/ef/<id>.jpg, /736x/ab/cd/ef/<id>.jpg, /originals/ab/cd/ef/<id>.jpg
    The final filename (without extension) is identical across sizes.
    """
    name = os.path.basename(urlparse(image_url).path)
    return os.path.splitext(name)[0].lower()


def load_history():
    """Load previously downloaded IDs, file hashes and the last image number."""

    global downloaded_count

    if os.path.exists(history_file):
        with open(history_file, "r", encoding="utf-8") as file:
            for line in file:
                image_id = line.strip()
                if image_id:
                    seen_image_ids.add(image_id)

    highest_number = 0

    for name in os.listdir(folder):

        path = os.path.join(folder, name)

        if not os.path.isfile(path) or name.startswith("."):
            continue

        with open(path, "rb") as file:
            downloaded_hashes.add(
                hashlib.sha256(file.read()).hexdigest()
            )

        match = re.match(r"image_(\d+)\.", name)
        if match:
            highest_number = max(highest_number, int(match.group(1)))

    # Continue numbering instead of overwriting old files
    downloaded_count = highest_number


def remember_image_id(image_id):
    seen_image_ids.add(image_id)
    with open(history_file, "a", encoding="utf-8") as file:
        file.write(image_id + "\n")


load_history()
start_count = downloaded_count

if seen_image_ids or downloaded_hashes:
    print(
        f"Found {len(downloaded_hashes)} existing images in folder "
        f"- they will be skipped."
    )


# ==========================================
# 4. IMAGE DOWNLOAD FUNCTION
# ==========================================

def download_image(image_url):

    global downloaded_count, rejected_count

    try:

        response = session.get(
            image_url,
            timeout=30
        )

        response.raise_for_status()

        if not response.headers.get(
            "Content-Type", ""
        ).lower().startswith("image/"):

            return False

        image_bytes = response.content

        # Validate actual image
        try:
            image = Image.open(BytesIO(image_bytes))
            image.load()

        except Exception:
            return False

        width, height = image.size

        # Skip images with logos / watermarks (overlaid text)
        if image_filters.has_logo_or_watermark(image):
            rejected_count += 1
            print("Skipped: logo/watermark found")
            return None

        # Avoid duplicate image files (checked on the original download)
        image_hash = hashlib.sha256(
            image_bytes
        ).hexdigest()

        if image_hash in downloaded_hashes:
            return False

        # Determine correct extension
        extension = image.format.lower()

        if extension == "jpeg":
            extension = "jpg"

        if extension not in [
            "jpg", "png", "webp", "gif", "avif", "bmp"
        ]:
            return False

        # Upscale small images to at least MIN_WIDTH x MIN_HEIGHT
        upscaled_note = ""

        if width < MIN_WIDTH or height < MIN_HEIGHT:

            scale = max(
                MIN_WIDTH / width,
                MIN_HEIGHT / height
            )

            new_size = (
                round(width * scale),
                round(height * scale)
            )

            resized = image.resize(
                new_size,
                Image.LANCZOS
            )

            # PNG if the image has transparency, otherwise
            # high-quality JPG (GIF/AVIF can't be re-saved reliably)
            buffer = BytesIO()

            if resized.mode in ("RGBA", "LA", "P"):
                resized.save(buffer, format="PNG")
                extension = "png"
            else:
                resized.convert("RGB").save(
                    buffer, format="JPEG", quality=95
                )
                extension = "jpg"

            image_bytes = buffer.getvalue()

            upscaled_note = (
                f" upscaled from {width}x{height}"
            )

            width, height = new_size

        downloaded_count += 1

        filename = (
            f"image_{downloaded_count}.{extension}"
        )

        filepath = os.path.join(
            folder,
            filename
        )

        with open(filepath, "wb") as file:
            file.write(image_bytes)

        downloaded_hashes.add(image_hash)

        print(
            f"[{downloaded_count - start_count}/{image_count}] "
            f"Saved: {filename} "
            f"({width}x{height}{upscaled_note})"
        )

        return True

    except requests.HTTPError:

        # e.g. /originals/ not available for this pin - the
        # next size will be tried, no need to print anything
        return False

    except requests.RequestException as error:

        print("Download error:", error)
        return False


# ==========================================
# 5. GET HIGHEST RESOLUTION CANDIDATES
# ==========================================

def get_image_candidates(page):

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
                        alt: img.alt || "",
                        top: Math.round(r.top + window.scrollY),
                        left: Math.round(r.left + window.scrollX),
                        width: r.width,
                        height: r.height,
                        renderedWidth: r.width,
                        renderedHeight: r.height,
                    };
                })
                .filter(item => item.renderedWidth >= 100 && item.renderedHeight >= 100);

            items.sort((a, b) => (a.top - b.top) || (a.left - b.left));
            return items;
        }
    """)

    # image_id -> list of (score, url) for every size of that image
    groups = {}
    descriptions = {}

    for item in image_data:

        candidates = []

        srcset = item.get("srcset", "")

        # Extract available srcset variants
        if srcset:

            for part in srcset.split(","):

                pieces = part.strip().split()

                if not pieces:
                    continue

                image_url = pieces[0]
                descriptor = (
                    pieces[1] if len(pieces) > 1 else "1x"
                )

                score = 0

                if descriptor.endswith("w"):

                    try:
                        score = int(descriptor[:-1])

                    except ValueError:
                        pass

                elif descriptor.endswith("x"):

                    try:
                        score = float(
                            descriptor[:-1]
                        ) * 1000

                    except ValueError:
                        pass

                candidates.append(
                    (score, image_url)
                )

        # Include currently selected image
        current_src = item.get("src", "")

        if current_src:

            candidates.append(
                (0, current_src)
            )

        for score, image_url in candidates:

            if urlparse(image_url).hostname != "i.pinimg.com":
                continue

            image_id = get_image_id(image_url)

            if not image_id:
                continue

            groups.setdefault(image_id, []).append(
                (score, image_url)
            )

            if item.get("alt"):
                descriptions[image_id] = item["alt"]

    # One entry per unique image: (image_id, [urls, largest first])
    result = []

    for image_id, variants in groups.items():

        variants.sort(key=lambda v: v[0], reverse=True)

        urls = []

        # Pinterest usually also has the full-size file under /originals/,
        # even when the page only lists smaller sizes. Try it first.
        sample = urlparse(variants[0][1])
        parts = sample.path.lstrip("/").split("/")
        if len(parts) > 1 and parts[0] != "originals":
            parts[0] = "originals"
            urls.append(
                f"{sample.scheme}://{sample.hostname}/" + "/".join(parts)
            )

        for _, image_url in variants:
            if image_url not in urls:
                urls.append(image_url)

        result.append(
            (image_id, urls, descriptions.get(image_id, ""))
        )

    return result


# ==========================================
# 6. OPEN PINTEREST
# ==========================================

# Browser profile folder - keeps your Pinterest login between runs
# so you only have to log in once (contains cookies: keep it private)
PROFILE_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "browser_profile"
)


def sync_cookies(context):
    """Use the browser's session cookies for image requests."""
    for cookie in context.cookies():
        session.cookies.set(
            cookie["name"],
            cookie["value"],
            domain=cookie.get("domain")
        )


def is_logged_in(context):
    # Pinterest sets _auth=1 for logged-in users
    return any(
        c["name"] == "_auth" and c["value"] == "1"
        for c in context.cookies("https://www.pinterest.com")
    )


try:

    with sync_playwright() as p:

        context = p.chromium.launch_persistent_context(
            PROFILE_DIR,
            headless=False,
            viewport={
                "width": 1400,
                "height": 1000
            }
        )

        page = (
            context.pages[0]
            if context.pages
            else context.new_page()
        )

        search_url = (
            "https://www.pinterest.com/search/pins/?q="
            + quote(image_filters.jewelry_query(keyword))
        )

        print("\nOpening search...")

        page.goto(
            search_url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        page.wait_for_timeout(5000)

        print("\nBrowser opened.")
        print("Sign in normally if the site asks you to.")
        print("Wait until your search results are visible.")

        input(
            "\nPress ENTER here when results are visible: "
        )

        if not is_logged_in(context):

            print(
                "\nWARNING: Your account is not connected."
                "\nGuests only get about 40-50 images,"
                " then results stop loading."
                "\nSign in in the browser window (you only need to"
                " do this once - the login is saved)."
            )

            input(
                "\nPress ENTER after logging in "
                "(or ENTER to continue as guest): "
            )

        sync_cookies(context)

        print("\nStarting collection...\n")

        # ==================================
        # 7. SEARCH AND DOWNLOAD
        # ==================================

        no_new_images = 0
        scroll_number = 0

        # Keep going until the target is reached or Pinterest
        # has clearly run out of results (see stall check below)
        while downloaded_count - start_count < image_count:

            scroll_number += 1

            print(
                f"\nScanning results page "
                f"{scroll_number}..."
            )

            candidates = get_image_candidates(page)

            new_images = 0
            rejected_before = rejected_count

            for image_id, urls, description in candidates:

                if downloaded_count - start_count >= image_count:
                    break

                # Already saved (this run or a previous run)
                if image_id in seen_image_ids:
                    continue

                # Skip pins whose description is not about jewelry
                if not image_filters.looks_like_jewelry(description):
                    rejected_count += 1
                    remember_image_id(image_id)
                    continue

                # Try the largest size first, stop at the first success
                # (or rejection - other sizes are the same picture)
                for image_url in urls:
                    result = download_image(image_url)
                    if result:
                        new_images += 1
                    if result is not False:
                        break

                # Remember it either way so it is never retried
                remember_image_id(image_id)

            if downloaded_count - start_count >= image_count:
                break

            # Skipped pins still mean new results are loading
            if new_images == 0 and rejected_count == rejected_before:
                no_new_images += 1

            else:
                no_new_images = 0

            if no_new_images >= 10:

                # Pinterest stopped loading pins - usually a login /
                # sign-up popup. Let the user fix it instead of quitting.
                print(
                    f"\nResults stopped loading new images "
                    f"({downloaded_count - start_count}/{image_count} saved)."
                    "\nCheck the browser: if there is a sign-in or sign-up"
                    " popup, sign in there."
                )

                answer = input(
                    "Press ENTER to continue, or type q to stop: "
                ).strip().lower()

                if answer == "q":
                    break

                sync_cookies(context)
                no_new_images = 0

            # Keep the mouse over the results so wheel scrolling
            # reaches the pin grid
            page.mouse.move(700, 500)

            # Scroll to load more results. When stuck, jump to the
            # bottom and wait longer so Pinterest loads the next batch.
            if no_new_images >= 3:
                page.mouse.wheel(0, 4000)
                page.evaluate(
                    "window.scrollTo(0, document.body.scrollHeight)"
                )
                page.wait_for_timeout(4000)
            else:
                page.mouse.wheel(0, 700)
                page.wait_for_timeout(2500)

        # ==================================
        # 8. FINAL SUMMARY
        # ==================================

        print("\n================================")
        print("COLLECTION COMPLETED")
        print("================================")

        print("Keyword:", keyword)
        print("Requested:", image_count)
        print("Downloaded:", downloaded_count - start_count)
        print("Skipped (not jewelry / logo / watermark):", rejected_count)

        print("Folder:", folder)

        if downloaded_count - start_count < image_count:

            print(
                "\nSome images could not be collected. "
                "The site may have limited the available "
                "results or image resolutions."
            )

        context.close()


except KeyboardInterrupt:

    print("\nCollection stopped by user.")

except Exception as error:

    print("\nProgram error:", error)


print("\nProgram finished.")
