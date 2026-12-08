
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


# ==========================================
# 1. USER INPUT
# ==========================================

keyword = input("Enter Pinterest search keyword: ").strip()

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
print("PINTEREST IMAGE COLLECTOR")
print("================================")
print("Keyword:", keyword)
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
downloaded_count = 0


# ==========================================
# 4. IMAGE DOWNLOAD FUNCTION
# ==========================================

def download_image(image_url):

    global downloaded_count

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

        # Skip small thumbnails
        if width < MIN_WIDTH or height < MIN_HEIGHT:

            print(
                f"Skipped low resolution: "
                f"{width}x{height}"
            )

            return False

        # Avoid duplicate image files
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
            f"[{downloaded_count}/{image_count}] "
            f"Saved: {filename} "
            f"({width}x{height})"
        )

        return True

    except requests.RequestException as error:

        print("Download error:", error)
        return False


# ==========================================
# 5. GET HIGHEST RESOLUTION CANDIDATES
# ==========================================

def get_image_candidates(page):

    image_data = page.locator("img").evaluate_all("""
        elements => elements.map(img => ({
            src: img.currentSrc || img.src,
            srcset: img.srcset,
            width: img.naturalWidth,
            height: img.naturalHeight
        }))
    """)

    candidates = []

    for item in image_data:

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

    # Largest declared variants first
    candidates.sort(
        key=lambda item: item[0],
        reverse=True
    )

    # Remove duplicate URLs
    unique_candidates = []
    seen = set()

    for score, image_url in candidates:

        if image_url in seen:
            continue

        seen.add(image_url)

        parsed = urlparse(image_url)

        if parsed.hostname != "i.pinimg.com":
            continue

        unique_candidates.append(image_url)

    return unique_candidates


# ==========================================
# 6. OPEN PINTEREST
# ==========================================

try:

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False
        )

        context = browser.new_context(
            viewport={
                "width": 1400,
                "height": 1000
            }
        )

        page = context.new_page()

        search_url = (
            "https://www.pinterest.com/search/pins/?q="
            + quote(keyword)
        )

        print("\nOpening Pinterest...")

        page.goto(
            search_url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        page.wait_for_timeout(5000)

        print("\nPinterest browser opened.")
        print("Log in normally if Pinterest requires it.")
        print("Wait until your search results are visible.")

        input(
            "\nPress ENTER here when results are visible: "
        )

        # Use browser session cookies for image requests
        for cookie in context.cookies():

            session.cookies.set(
                cookie["name"],
                cookie["value"],
                domain=cookie.get("domain")
            )

        print("\nStarting collection...\n")

        # ==================================
        # 7. SEARCH AND DOWNLOAD
        # ==================================

        no_new_images = 0

        for scroll_number in range(150):

            if downloaded_count >= image_count:
                break

            print(
                f"\nScanning results page "
                f"{scroll_number + 1}..."
            )

            candidates = get_image_candidates(page)

            new_images = 0

            for image_url in candidates:

                if downloaded_count >= image_count:
                    break

                if download_image(image_url):
                    new_images += 1

            if new_images == 0:
                no_new_images += 1

            else:
                no_new_images = 0

            if no_new_images >= 8:

                print(
                    "\nNo additional accessible "
                    "high-resolution images found."
                )

                break

            # Scroll to load more results
            page.evaluate(
                "window.scrollBy(0, 1200)"
            )

            page.wait_for_timeout(2500)

        # ==================================
        # 8. FINAL SUMMARY
        # ==================================

        print("\n================================")
        print("COLLECTION COMPLETED")
        print("================================")

        print("Keyword:", keyword)
        print("Requested:", image_count)
        print("Downloaded:", downloaded_count)

        print("Folder:", folder)

        if downloaded_count < image_count:

            print(
                "\nSome images could not be collected. "
                "Pinterest may have limited the available "
                "results or image resolutions."
            )

        browser.close()


except KeyboardInterrupt:

    print("\nCollection stopped by user.")

except Exception as error:

    print("\nProgram error:", error)


print("\nProgram finished.")
