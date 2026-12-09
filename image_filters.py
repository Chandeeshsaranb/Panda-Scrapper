"""
Filters shared by the web app (scraper.py) and the CLI (img.py):

  * jewelry-only searching  - every search is turned into a jewelry search
                              and pins whose description is clearly not
                              jewelry are skipped
  * logo / watermark check  - images with overlaid text (shop names,
                              @handles, URLs, stock-photo watermarks,
                              text logos) are rejected

Text detection uses RapidOCR when it is installed
(pip install rapidocr_onnxruntime) and otherwise falls back to an
OpenCV-only detector that looks for lines of character-shaped marks.
"""

import re
import threading

import cv2
import numpy as np


# ==========================================
# JEWELRY-ONLY SEARCH
# ==========================================

JEWELRY_WORDS = {
    "jewel", "jewels", "jewelry", "jewellery", "jewelery", "jewelries",
    "ring", "rings", "necklace", "necklaces", "earring", "earrings",
    "stud", "studs", "hoop", "hoops", "jhumka", "jhumkas", "jhumki",
    "bracelet", "bracelets", "bangle", "bangles", "kada", "cuff", "cuffs",
    "pendant", "pendants", "locket", "lockets", "chain", "chains",
    "choker", "chokers", "anklet", "anklets", "payal", "brooch", "brooches",
    "tiara", "tiaras", "crown", "maang", "tikka", "nath", "nose",
    "mangalsutra", "haram", "kundan", "polki", "temple", "charm", "charms",
    "gem", "gems", "gemstone", "gemstones", "diamond", "diamonds",
    "pearl", "pearls", "ruby", "rubies", "emerald", "emeralds",
    "sapphire", "sapphires", "gold", "golden", "silver", "platinum",
    "sterling", "karat", "carat", "18k", "22k", "24k", "14k",
    "engagement", "wedding", "bridal", "solitaire", "jeweler", "jeweller",
    "goldsmith", "accessory", "accessories", "cufflink", "cufflinks",
    "toe", "armlet", "waistband", "kamarbandh", "ornament", "ornaments",
}


def _words(text):
    return set(re.findall(r"[a-z0-9]+", (text or "").lower()))


def jewelry_query(keyword):
    """'flower' -> 'flower jewelry'; 'gold ring' stays as it is."""
    keyword = keyword.strip()
    if _words(keyword) & JEWELRY_WORDS:
        return keyword
    return f"{keyword} jewelry"


def looks_like_jewelry(description):
    """
    Decide from the pin's description (its image alt text) whether it is
    jewelry. Pins without a useful description are kept, since the search
    itself is already a jewelry search.
    """
    words = _words(description)

    # Pinterest's generic alt texts ("This may contain: ...") carry the
    # real description after the colon; short/empty ones say nothing.
    if len(words) < 3:
        return True

    # A real description with nothing about jewelry in it is rejected
    return bool(words & JEWELRY_WORDS)


# ==========================================
# LOGO / WATERMARK DETECTION
# ==========================================

try:
    from rapidocr_onnxruntime import RapidOCR   # optional, more accurate
    _ocr = RapidOCR()
except Exception:
    _ocr = None

_ocr_lock = threading.Lock()
TEXT_DETECTOR = "rapidocr" if _ocr else "opencv"

# A run of this many letter-like marks in a row counts as text
MIN_TEXT_CHARS = 5


def _to_gray(image):
    """PIL image -> grayscale numpy array, longest side at most 1000 px."""
    rgb = np.asarray(image.convert("RGB"))
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

    h, w = gray.shape
    scale = 1000 / max(h, w)
    if scale < 1:
        gray = cv2.resize(gray, (round(w * scale), round(h * scale)),
                          interpolation=cv2.INTER_AREA)
    return gray


def _has_text_rapidocr(image):
    rgb = np.asarray(image.convert("RGB"))
    h, w = rgb.shape[:2]
    scale = 1280 / max(h, w)
    if scale < 1:
        rgb = cv2.resize(rgb, (round(w * scale), round(h * scale)),
                         interpolation=cv2.INTER_AREA)

    with _ocr_lock:
        result, _ = _ocr(rgb[:, :, ::-1])     # RapidOCR expects BGR
    for _box, text, score in result or []:
        cleaned = re.sub(r"[\s\W_]+", "", text, flags=re.UNICODE)
        if float(score) >= 0.6 and len(cleaned) >= 3:
            return True
    return False


def _character_boxes(gray):
    """Boxes of blobs that are shaped like printed characters."""
    H, W = gray.shape

    mser = cv2.MSER_create(5, 20, int(H * W * 0.005))
    regions, boxes = mser.detectRegions(gray)

    chars = []
    for points, (x, y, w, h) in zip(regions, boxes):
        if h < 8 or h > H * 0.12 or w < 2:
            continue
        aspect = w / h
        if aspect < 0.1 or aspect > 1.3:
            continue
        fill = len(points) / (w * h)
        if fill < 0.15 or fill > 0.9:
            continue
        chars.append((x, y, w, h))

    # MSER reports the same character at several thresholds - keep one
    chars.sort(key=lambda b: b[2] * b[3], reverse=True)
    kept = []
    for x, y, w, h in chars:
        cx, cy = x + w / 2, y + h / 2
        if any(kx <= cx <= kx + kw and ky <= cy <= ky + kh
               for kx, ky, kw, kh in kept):
            continue
        kept.append((x, y, w, h))
    return kept


def _has_corner_logo_or_text(gray, boxes):
    """
    Catch compact shop logos / non-English watermarks in the 4 corners
    (e.g. Telugu/Hindi/Arabic text + icon) where characters may be wider
    or fewer than MIN_TEXT_CHARS in a single English baseline.
    """
    H, W = gray.shape
    inner = [
        b for b in boxes
        if b[0] >= 10 and b[1] >= 10 and b[0] + b[2] <= W - 10 and b[1] + b[3] <= H - 10
    ]
    corners = (
        [b for b in inner if b[0] + b[2] < W * 0.40 and b[1] + b[3] < H * 0.28],
        [b for b in inner if b[0] > W * 0.60 and b[1] + b[3] < H * 0.28],
        [b for b in inner if b[0] + b[2] < W * 0.40 and b[1] > H * 0.72],
        [b for b in inner if b[0] > W * 0.60 and b[1] > H * 0.72],
    )
    for group in corners:
        if len(group) >= 7:
            return True
        if len(group) >= 5:
            # Check if at least 3 character boxes sit on roughly the same row
            row_sorted = sorted(group, key=lambda b: b[0])
            for i in range(len(row_sorted)):
                xi, yi, wi, hi = row_sorted[i]
                row_count = 1
                last_x = xi + wi
                for j in range(i + 1, len(row_sorted)):
                    xj, yj, wj, hj = row_sorted[j]
                    if xj - last_x <= max(hi, hj) * 1.2 and abs(yi - yj) <= max(hi, hj) * 0.6:
                        row_count += 1
                        last_x = max(last_x, xj + wj)
                if row_count >= 3:
                    return True
    return False


def _has_text_opencv(image):
    """
    Look for a line of 5+ character-like marks: similar height, sitting on
    the same baseline, closely spaced, with the varied widths real letters
    have (repeated chain links / beads are all the same width).
    """
    gray = _to_gray(image)
    raw_boxes = _character_boxes(gray)
    if _has_corner_logo_or_text(gray, raw_boxes):
        return True

    boxes = sorted(raw_boxes, key=lambda b: b[0])

    n = len(boxes)
    if n < MIN_TEXT_CHARS:
        return False

    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(n):
        xi, yi, wi, hi = boxes[i]
        for j in range(i + 1, n):
            xj, yj, wj, hj = boxes[j]
            gap = xj - (xi + wi)
            if gap > 0.6 * max(hi, hj):
                break       # sorted by x - nothing further is close
            if gap < -0.3 * min(wi, wj):
                continue    # overlapping, not side by side
            if max(hi, hj) / min(hi, hj) > 1.35:
                continue
            if abs((yi + hi) - (yj + hj)) > 0.25 * max(hi, hj):
                continue    # different baselines
            parent[find(i)] = find(j)

    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(boxes[i])

    for line in groups.values():
        if len(line) < MIN_TEXT_CHARS:
            continue
        widths = np.array([b[2] for b in line], dtype=float)
        heights = np.array([b[3] for b in line], dtype=float)
        if widths.std() / widths.mean() < 0.15:
            continue        # identical repeating shapes, not letters
        if heights.std() / heights.mean() > 0.2:
            continue
        return True

    return False


def has_logo_or_watermark(image):
    """True if the image (a PIL image) has visible overlaid text or corner logo."""
    try:
        if _ocr and _has_text_rapidocr(image):
            return True
        if _ocr:
            gray = _to_gray(image)
            return _has_corner_logo_or_text(gray, _character_boxes(gray))
        return _has_text_opencv(image)
    except Exception:
        return False
