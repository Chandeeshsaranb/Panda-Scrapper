<div align="center">

<img src="static/logo.png" alt="Panda Image Scrapper logo" width="140" style="border-radius: 50%">

# 🐼 Panda Image Scrapper

### Search it. Collect it. Download it.

**A local web app that collects high-quality images for any keyword, organises every search into its own section, and lets you download one image, a selection, or a whole collection in a single click.**

<br>

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=for-the-badge&logo=flask&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-Chromium-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-Imaging-FF6F00?style=for-the-badge&logo=python&logoColor=white)

![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-7C5CFF?style=flat-square)
![UI](https://img.shields.io/badge/UI-Dark%20%26%20Light-22C3A6?style=flat-square)
![Runs](https://img.shields.io/badge/Runs-100%25%20Local-EF4D5A?style=flat-square)
![Duplicates](https://img.shields.io/badge/Duplicates-Zero-2FBF71?style=flat-square)

<br>

[✨ Features](#-features) •
[📸 Screenshots](#-screenshots) •
[🚀 Quick Start](#-quick-start) •
[🧭 User Guide](#-user-guide) •
[⚙️ How It Works](#%EF%B8%8F-how-it-works) •
[🛠️ Configuration](#%EF%B8%8F-configuration) •
[🩺 Troubleshooting](#-troubleshooting)

</div>

---

## 📖 Table of Contents

1. [✨ Features](#-features)
2. [📸 Screenshots](#-screenshots)
3. [🚀 Quick Start](#-quick-start)
4. [🧭 User Guide](#-user-guide)
   - [🔍 Searching](#-searching)
   - [🗂️ Image sections](#%EF%B8%8F-image-sections)
   - [⬇️ Downloading](#%EF%B8%8F-downloading)
   - [🖼️ Full-screen viewer](#%EF%B8%8F-full-screen-viewer)
   - [🔐 Connecting your account](#-connecting-your-account)
   - [⌨️ Keyboard shortcuts](#%EF%B8%8F-keyboard-shortcuts)
5. [💻 Command-line version](#-command-line-version)
6. [⚙️ How It Works](#%EF%B8%8F-how-it-works)
7. [📁 Project Structure](#-project-structure)
8. [🛠️ Configuration](#%EF%B8%8F-configuration)
9. [🔌 API Reference](#-api-reference)
10. [🩺 Troubleshooting](#-troubleshooting)
11. [🔒 Privacy & Security](#-privacy--security)
12. [⚖️ Responsible Use](#%EF%B8%8F-responsible-use)

---

## ✨ Features

<table>
<tr>
<td width="50%" valign="top">

### 🎯 Smart collecting
- 🔍 **Search any keyword** and watch images appear **live** as they're saved
- 🏆 **Highest quality first:** tries the full-size original before smaller versions
- 🔎 **Automatic upscaling:** small images are enlarged to at least **600 × 400**
- ♻️ **Zero duplicates:** the same image is never saved twice, even across runs
- ➕ **Get more:** top up any section with new images at any time
- ⏹️ **Stop anytime:** cancel a running search with one click

</td>
<td width="50%" valign="top">

### 🎨 Beautiful interface
- 🌗 **Dark & light themes** that remember your choice
- 🗂️ **Sidebar of sections:** one per search, with cover thumbnails
- 🧱 **Masonry gallery** with an adjustable image-size slider
- 🖼️ **Full-screen viewer** with arrow-key navigation
- 🔔 **Toast notifications** and a live progress bar that auto-closes
- 🐼 **Custom panda branding** throughout

</td>
</tr>
<tr>
<td width="50%" valign="top">

### ⬇️ Flexible downloads
- 💾 **Single image:** hover and click **Save**
- ☑️ **Selection:** pick several and download them as a `.zip`
- 📦 **Whole section:** **Download all** in one `.zip`
- 🗑️ **Delete** single images, selections or entire sections

</td>
<td width="50%" valign="top">

### 🔐 Account & privacy
- 🔑 **Connect with email & password** right inside the app
- 🪟 **Browser-window sign-in** fallback for 2-step verification
- 💤 **Sign in once per device:** the session is remembered
- 🚫 **Password never stored**, and the app only listens on your own computer

</td>
</tr>
</table>

---

## 📸 Screenshots

<div align="center">

### 🏠 Home screen
<img src="docs/screenshots/home-dark.png" alt="Home screen" width="90%">

<br><br>

### 🗂️ Section gallery (dark theme)
<img src="docs/screenshots/gallery-dark.png" alt="Gallery in dark theme" width="90%">

<br><br>

### ☀️ Section gallery (light theme)
<img src="docs/screenshots/gallery-light.png" alt="Gallery in light theme" width="90%">

<br><br>

<table>
<tr>
<td align="center"><b>🖼️ Full-screen viewer</b><br><br><img src="docs/screenshots/lightbox.png" alt="Full-screen viewer"></td>
<td align="center"><b>🔐 Connect account</b><br><br><img src="docs/screenshots/connect-account.png" alt="Connect account window"></td>
</tr>
</table>

<sub>Screenshots use generated demo images.</sub>

</div>

---

## 🚀 Quick Start

### ✅ Requirements

| | Requirement | Notes |
|---|---|---|
| 🐍 | **Python 3.10+** | Tested on Python 3.13 |
| 🌐 | **Internet connection** | Needed to search and download |
| 💽 | **~300 MB free disk** | For the Chromium browser used behind the scenes |

### 1️⃣ Get the code

```bash
git clone https://github.com/Chandeeshsaranb/Pinterest-scrapper.git
cd Pinterest-scrapper
```

### 2️⃣ Install the dependencies

```bash
pip install -r requirements.txt
```

### 3️⃣ Install the browser engine *(one time only)*

```bash
python -m playwright install chromium
```

### 4️⃣ Start the app 🎉

```bash
python app.py
```

You'll see:

```text
Panda Image Scrapper is running.
Open http://127.0.0.1:5000 in your browser
```

### 5️⃣ Open it

👉 Go to **<http://127.0.0.1:5000>** in your browser.

> [!TIP]
> Keep the terminal window open while you use the site. Press **`Ctrl + C`** in the terminal to stop the app.

---

## 🧭 User Guide

### 🔍 Searching

1. Type what you're looking for in the **search bar**, e.g. *`gold bracelet for men`*.
2. Set **Images** to how many **new** images you want (1–500, default **20**).
3. Click **Search** or press **Enter**.

A progress card shows what's happening, and images **pop into the gallery as they're saved**. When the search finishes, the card closes itself after 2 seconds.

> [!NOTE]
> The number you enter means **new** images. If a section already has 40 images and you ask for 20, you end up with 60, with **no repeats**.

💡 Don't know what to search? Click one of the **suggestion chips** under the search bar on the home screen.

---

### 🗂️ Image sections

Every search gets its **own section** in the left sidebar.

| Element | What it does |
|---|---|
| 🖼️ **Cover thumbnail** | Shows the newest image in the section |
| 🔢 **Image count** | How many images the section holds |
| 🟢 **Pulsing dot** | The section is being collected right now |
| 🗑️ **Trash icon** *(on hover)* | Deletes the whole section |
| 🔎 **Filter sections…** | Quickly find a section by name |
| ➕ **New search** | Returns to the home screen with an empty search bar |
| 📊 **Sections / Images** | Totals across your whole library |

Inside a section you'll find:

- **➕ Get more:** collects more new images for the same keyword
- **⬇️ Download all:** downloads the whole section as a `.zip`
- **↕️ Sort:** *Newest first* or *Oldest first*
- **📏 Size slider:** makes gallery tiles bigger or smaller (remembered)

Click ☰ (top-left) to **hide or show the sidebar**, and ☀️/🌙 (top-right) to **switch theme**.

---

### ⬇️ Downloading

| I want to… | Do this |
|---|---|
| 💾 Download **one** image | Hover it → click **Save** |
| ☑️ Download **some** images | Tick the ✓ box on each (or **Ctrl + click**) → **Download selected** |
| 📦 Download **everything** | Click **Download all** in the section header |
| ✅ Select every image | Click **Select all** (click again to clear) |
| 🗑️ Delete images | Hover → 🗑️, or select several → **Delete selected** |

> [!TIP]
> Downloading a single selected image gives you the file directly. Two or more are bundled into a `.zip` named after the section.

---

### 🖼️ Full-screen viewer

Click any image to open it full-screen. The viewer shows the **file name, real resolution and position** (e.g. *3 of 12*) and has **Download** and **Delete** buttons. Use ◀ ▶ or the arrow keys to move between images.

---

### 🔐 Connecting your account

Without a connected account, results are limited to roughly **40–50 images per search**. Connect once per device to remove the limit.

1. In the sidebar, click **Connect account**.
2. Enter your **email** and **password**.
3. Click **Connect**. It takes 10–60 seconds.
4. The status turns 🟢 **Account connected**.

| Status | Meaning |
|---|---|
| 🟢 **Account connected** | Full results available |
| 🔴 **Not connected · results limited** | Searches stop after ~45 images |
| ⚪ **Checking account…** | The app is starting up |

> [!IMPORTANT]
> **Email only:** the sign-in form accepts an email address, not a username.
>
> **2-step verification or a security check?** Click **Sign in with a browser window** in the connect dialog. A normal browser window opens where you can finish signing in by hand; it closes by itself once you're in.

To sign out on a shared computer, click **Disconnect** next to the status.

---

### ⌨️ Keyboard shortcuts

| Key | Action |
|:---:|---|
| <kbd>/</kbd> | Jump to the search bar |
| <kbd>Enter</kbd> | Start the search |
| <kbd>Ctrl</kbd> + <kbd>Click</kbd> | Select / unselect an image |
| <kbd>←</kbd> <kbd>→</kbd> | Previous / next image in the viewer |
| <kbd>Esc</kbd> | Close the viewer or the connect dialog |

---

## 💻 Command-line version

Prefer the terminal? `img.py` does the same collecting without the web interface:

```bash
python img.py
```

```text
Enter search keyword: gold bracelet for men
How many images do you want to collect? 50
```

A browser window opens. Sign in if needed, wait for results to appear, then press **Enter** in the terminal. Progress is printed line by line:

```text
[1/50] Saved: image_1.jpg (736x1104)
[2/50] Saved: image_2.jpg (600x763 upscaled from 236x300)
...
```

If results stop loading, the script **pauses** and asks you to check the browser. Press **Enter** to continue or type **q** to stop.

> [!NOTE]
> The web app and the command-line version share the same image library and download history, so neither will repeat an image the other already saved.

---

## ⚙️ How It Works

```mermaid
flowchart LR
    A([🔍 You search<br>a keyword]):::user --> B[🌐 Hidden Chromium<br>opens results]:::browser
    B --> C[📜 Scrolls &<br>finds images]:::browser
    C --> D{♻️ Seen<br>before?}:::check
    D -- Yes --> C
    D -- No --> E[🏆 Try full-size<br>original first]:::dl
    E --> F{📏 At least<br>600×400?}:::check
    F -- No --> G[🔎 Upscale<br>with Lanczos]:::dl
    F -- Yes --> H
    G --> H[💾 Save to<br>section folder]:::save
    H --> I([🖼️ Appears live<br>in the gallery]):::user

    classDef user fill:#7c5cff,stroke:#5a3fd6,color:#fff
    classDef browser fill:#22c3a6,stroke:#179a83,color:#fff
    classDef check fill:#f7971e,stroke:#c77612,color:#fff
    classDef dl fill:#2f80ed,stroke:#1d5fb8,color:#fff
    classDef save fill:#2fbf71,stroke:#1f9254,color:#fff
```

### ♻️ No duplicates, ever

The same picture is usually available in several sizes, each at a different web address:

```text
/236x/ab/cd/ef/7f3c9a1e2b.jpg      ← small thumbnail
/736x/ab/cd/ef/7f3c9a1e2b.jpg      ← medium
/originals/ab/cd/ef/7f3c9a1e2b.jpg ← full size
```

The file name (`7f3c9a1e2b`) is the same across all sizes, so the app uses it as the image's **ID**. Each ID is downloaded **once**, and two safety nets back this up:

| Check | Protects against |
|---|---|
| 🆔 **Image ID** | The same image in different sizes |
| 📝 **`.downloaded_ids.txt`** (per section) | Re-downloading on later searches or "Get more" |
| 🔐 **SHA-256 file hash** | Identical files under different IDs |

> [!NOTE]
> Deleting an image keeps its ID in the history, so it **won't come back** on the next "Get more". Deleting a **whole section** clears its history, so searching that keyword again starts fresh.

### 🏆 Best quality first

For every image the app tries, in order:

1. The **full-size original**
2. The largest size listed on the page
3. Smaller sizes, as a last resort

### 🔎 Upscaling

If the best available version is smaller than **600 × 400**, it is enlarged with **Lanczos resampling** and saved as high-quality JPG, or PNG if it has transparency. The terminal shows e.g. `upscaled from 236x300`.

> [!WARNING]
> Upscaling makes images **bigger**, not **sharper**. It cannot invent detail that isn't there.

### 🔁 Smart scrolling

The app scrolls the results like a person would. If nothing new appears for **3 rounds**, it jumps to the bottom and waits longer to trigger the next batch. After **15 empty rounds** it stops and tells you why: either the results ran out, or your account isn't connected.

---

## 📁 Project Structure

```text
📦 image-scrapper
├── 🐍 app.py                  # Flask web server (routes, jobs, downloads)
├── 🐍 scraper.py              # Collecting engine used by the web app
├── 🐍 img.py                  # Stand-alone command-line version
├── 📄 requirements.txt        # Python dependencies
├── 📄 README.md               # You are here 👋
│
├── 📂 templates/
│   └── 🌐 index.html          # The entire web interface (HTML + CSS + JS)
│
├── 📂 static/
│   ├── 🐼 logo.png            # Square logo (sidebar, home screen, dialog)
│   ├── 🐼 favicon.png         # Browser-tab icon
│   └── 🖼️ logo-full.jpg       # Original full-size logo photo
│
├── 📂 docs/screenshots/       # Images used in this README
│
├── 📂 Pinterest_Images/       # 🗂️ Your image library (git-ignored)
│   └── 📂 <keyword>/
│       ├── 🖼️ image_1.jpg …
│       └── 📝 .downloaded_ids.txt
│
└── 📂 browser_profile/        # 🔐 Saved sign-in session (git-ignored, keep private!)
```

---

## 🛠️ Configuration

Settings live at the top of [`scraper.py`](scraper.py):

| Setting | Default | Description |
|---|:---:|---|
| `MIN_WIDTH` | `600` | Images narrower than this are upscaled |
| `MIN_HEIGHT` | `400` | Images shorter than this are upscaled |
| `HEADLESS` | `True` | `False` shows the search browser window, which helps with debugging |
| `OUTPUT_DIR` | `Pinterest_Images/` | Where sections are saved |
| `PROFILE_DIR` | `browser_profile/` | Where the sign-in session is kept |

Other limits, in [`app.py`](app.py):

| Setting | Value | Where |
|---|:---:|---|
| 🔢 Images per search | **1 – 500** | `start_search()` |
| 🌐 Address | **127.0.0.1** | `app.run(host=…)` |
| 🚪 Port | **5000** | `app.run(port=…)` |

> [!TIP]
> **Port 5000 already in use?** Change `port=5000` at the bottom of `app.py` (e.g. to `8080`) and open `http://127.0.0.1:8080`.

---

## 🔌 API Reference

The web page talks to these local endpoints. You can call them yourself too:

| Method | Endpoint | Description |
|:---:|---|---|
| ![GET](https://img.shields.io/badge/GET-2fbf71?style=flat-square) | `/` | The web app |
| ![POST](https://img.shields.io/badge/POST-7c5cff?style=flat-square) | `/api/search` | Start a search, body `{"keyword": "...", "count": 20}` |
| ![GET](https://img.shields.io/badge/GET-2fbf71?style=flat-square) | `/api/job/<id>` | Progress of a search |
| ![POST](https://img.shields.io/badge/POST-7c5cff?style=flat-square) | `/api/job/<id>/stop` | Stop a running search |
| ![GET](https://img.shields.io/badge/GET-2fbf71?style=flat-square) | `/api/folders` | List all sections |
| ![GET](https://img.shields.io/badge/GET-2fbf71?style=flat-square) | `/api/folders/<section>` | List images in a section |
| ![DELETE](https://img.shields.io/badge/DELETE-ef4d5a?style=flat-square) | `/api/folders/<section>` | Delete a section |
| ![GET](https://img.shields.io/badge/GET-2fbf71?style=flat-square) | `/images/<section>/<file>` | View an image (`?download=1` to download) |
| ![DELETE](https://img.shields.io/badge/DELETE-ef4d5a?style=flat-square) | `/images/<section>/<file>` | Delete an image |
| ![GET](https://img.shields.io/badge/GET-2fbf71?style=flat-square) | `/zip/<section>` | Download a section as `.zip` (`?files=a.jpg,b.jpg` for a selection) |
| ![GET](https://img.shields.io/badge/GET-2fbf71?style=flat-square) | `/api/login` | Account status |
| ![POST](https://img.shields.io/badge/POST-7c5cff?style=flat-square) | `/api/login/credentials` | Connect with `{"email": "...", "password": "..."}` |
| ![POST](https://img.shields.io/badge/POST-7c5cff?style=flat-square) | `/api/login` | Open the browser-window sign-in |
| ![POST](https://img.shields.io/badge/POST-7c5cff?style=flat-square) | `/api/logout` | Disconnect the account |

<details>
<summary>🧪 <b>Example: start a search from the terminal</b></summary>

```bash
curl -X POST http://127.0.0.1:5000/api/search \
     -H "Content-Type: application/json" \
     -d '{"keyword": "minimal living room", "count": 10}'
# → {"job_id": "a1b2c3d4", "folder": "minimal living room"}

curl http://127.0.0.1:5000/api/job/a1b2c3d4
# → {"status": "running", "saved": ["image_1.jpg", ...], "requested": 10, ...}
```

</details>

---

## 🩺 Troubleshooting

<details>
<summary>🔴 <b>Searches stop at around 40–50 images</b></summary>

<br>

Your account isn't connected. Click **Connect account** in the sidebar and sign in once. After that, searches can collect far more images.

</details>

<details>
<summary>🔑 <b>"Couldn't sign in" or the sign-in keeps failing</b></summary>

<br>

- Make sure you entered your **email address**, not a username.
- Double-check the password with the **Show** button.
- If your account uses **2-step verification** or shows a **security check**, use **Sign in with a browser window** instead.

</details>

<details>
<summary>🚫 <b><code>ModuleNotFoundError: No module named 'flask'</code></b></summary>

<br>

Install the dependencies:

```bash
pip install -r requirements.txt
```

</details>

<details>
<summary>🌐 <b><code>Executable doesn't exist</code> / browser not found</b></summary>

<br>

The browser engine isn't installed yet:

```bash
python -m playwright install chromium
```

</details>

<details>
<summary>🚪 <b><code>Address already in use</code> (port 5000)</b></summary>

<br>

Another program is using port 5000, or the app is already running in another terminal. Close the other one, or change the port at the bottom of `app.py`.

</details>

<details>
<summary>⏳ <b>"A search is already running"</b></summary>

<br>

Only one search runs at a time. Wait for it to finish, or click **Stop** on the progress card.

</details>

<details>
<summary>🖼️ <b>The new logo doesn't show in the browser tab</b></summary>

<br>

Browsers cache tab icons. Press **`Ctrl + F5`** to force a refresh.

</details>

<details>
<summary>🔁 <b>I want to re-download a keyword from scratch</b></summary>

<br>

Delete the section with its 🗑️ icon in the sidebar. This also clears its download history, so the next search starts fresh.

</details>

---

## 🔒 Privacy & Security

| | |
|---|---|
| 🏠 **Runs locally** | The server only accepts connections from **your own computer** (`127.0.0.1`). Nobody else on your network can open it. |
| 🔑 **Password never saved** | It's typed into the sign-in form once and immediately discarded. Only the resulting session is kept. |
| 📂 **`browser_profile/` is private** | It holds your signed-in session. It is **git-ignored**; never share or upload it. |
| 🚪 **Sign out anytime** | **Disconnect** clears the saved session on this device. |
| 🛡️ **Safe file access** | Every file request is checked so it can't reach anything outside the image library. |

---

## ⚖️ Responsible Use

Panda Image Scrapper is meant for **personal use**, such as mood boards, reference collections and inspiration.

- 📜 Images belong to their **original creators**. Respect copyright and licences, and don't republish or sell images you don't have rights to.
- 🤝 Follow the **terms of service** of the sites you collect from.
- 🐢 Be considerate: the app scrolls at a human pace on purpose, so please don't modify it to hammer servers.
- 🚫 The app **does not bypass** CAPTCHAs, security checks or access restrictions.

---

<div align="center">

### 💜 Made with care, and a lot of bamboo 🎋

<img src="static/logo.png" alt="" width="60" style="border-radius: 50%">

**Panda Image Scrapper**

<sub>Built with Python · Flask · Playwright · Pillow</sub>

⭐ *If you find this useful, give the repo a star!* ⭐

</div>
