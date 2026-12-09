const { app, BrowserWindow, shell, dialog } = require("electron");
const { spawn, execFileSync } = require("child_process");
const http = require("http");
const net = require("net");
const path = require("path");
const fs = require("fs");

let mainWindow = null;
let backendProcess = null;
let backendPort = null;
let isQuitting = false;

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on("second-instance", () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });
}

function getFreePort() {
  return new Promise((resolve, reject) => {
    const server = net.createServer();
    server.unref();
    server.on("error", reject);
    server.listen(0, "127.0.0.1", () => {
      const { port } = server.address();
      server.close(() => resolve(port));
    });
  });
}

function waitForBackend(port, timeoutMs = 30000) {
  const start = Date.now();
  return new Promise((resolve, reject) => {
    function check() {
      if (isQuitting) return reject(new Error("Application is quitting"));
      if (backendProcess && backendProcess.exitCode !== null) {
        return reject(
          new Error(`Backend exited early with code ${backendProcess.exitCode}`)
        );
      }
      const req = http.get(`http://127.0.0.1:${port}/api/health`, (res) => {
        res.resume();
        if (res.statusCode === 200) {
          resolve();
        } else {
          retry();
        }
      });
      req.on("error", retry);
      req.setTimeout(1000, () => {
        req.destroy();
        retry();
      });
    }

    function retry() {
      if (Date.now() - start > timeoutMs) {
        return reject(new Error("Timed out waiting for Python backend."));
      }
      setTimeout(check, 250);
    }

    check();
  });
}

function startBackend(port) {
  const projectRoot = path.resolve(__dirname, "..");
  const packagedExe = path.join(
    process.resourcesPath,
    "backend",
    process.platform === "win32" ? "panda-backend.exe" : "panda-backend"
  );
  const localBundledExe = path.join(
    projectRoot,
    "dist-python",
    "panda-backend",
    process.platform === "win32" ? "panda-backend.exe" : "panda-backend"
  );

  const env = {
    ...process.env,
    PANDA_HOST: "127.0.0.1",
    PANDA_PORT: String(port),
    PYTHONUNBUFFERED: "1",
  };

  let cmd;
  let args = [];
  let cwd;

  if (app.isPackaged) {
    cmd = packagedExe;
    cwd = path.dirname(packagedExe);
    env.PANDA_DATA_DIR = app.getPath("userData");
    const bundledBrowsers = path.join(process.resourcesPath, "ms-playwright");
    if (fs.existsSync(bundledBrowsers)) {
      env.PLAYWRIGHT_BROWSERS_PATH = bundledBrowsers;
    }
  } else if (
    process.env.USE_BUNDLED_PYTHON === "1" &&
    fs.existsSync(localBundledExe)
  ) {
    cmd = localBundledExe;
    cwd = path.dirname(localBundledExe);
    env.PANDA_DATA_DIR = projectRoot;
  } else {
    cmd = process.env.PYTHON_PATH || "python";
    args = [path.join(projectRoot, "app.py")];
    cwd = projectRoot;
    env.PANDA_DATA_DIR = projectRoot;
  }

  backendProcess = spawn(cmd, args, {
    cwd,
    env,
    stdio: ["ignore", "pipe", "pipe"],
    windowsHide: true,
  });

  backendProcess.stdout.on("data", (chunk) => {
    process.stdout.write(`[backend] ${chunk}`);
  });
  backendProcess.stderr.on("data", (chunk) => {
    process.stderr.write(`[backend] ${chunk}`);
  });
}

function stopBackend() {
  if (!backendProcess || backendProcess.killed) return;
  const pid = backendProcess.pid;
  try {
    if (process.platform === "win32" && pid) {
      execFileSync("taskkill", ["/pid", String(pid), "/T", "/F"], {
        stdio: "ignore",
      });
    } else {
      backendProcess.kill("SIGTERM");
    }
  } catch {
    // Process already exited
  }
  backendProcess = null;
}

function createWindow() {
  const iconPath = path.join(
    app.isPackaged ? process.resourcesPath : path.resolve(__dirname, ".."),
    app.isPackaged ? "icon.png" : "static/favicon.png"
  );

  mainWindow = new BrowserWindow({
    width: 1280,
    height: 860,
    minWidth: 900,
    minHeight: 640,
    title: "Panda Image Scrapper",
    backgroundColor: "#0f1117",
    autoHideMenuBar: true,
    ...(fs.existsSync(iconPath) ? { icon: iconPath } : {}),
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  const splashHtml = `<!doctype html>
  <html>
    <head>
      <meta charset="utf-8" />
      <style>
        body {
          margin: 0; height: 100vh; display: flex; flex-direction: column;
          align-items: center; justify-content: center; gap: 14px;
          background: #0f1117; color: #e6e8ef;
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }
        .spinner {
          width: 34px; height: 34px; border-radius: 50%;
          border: 3px solid rgba(255,255,255,0.14);
          border-top-color: #e60023;
          animation: spin 0.8s linear infinite;
        }
        @keyframes spin { to { transform: rotate(360deg); } }
        .sub { color: #8c93a8; font-size: 13px; }
      </style>
    </head>
    <body>
      <div class="spinner"></div>
      <div>Starting Panda Image Scrapper...</div>
      <div class="sub">Launching embedded Python backend</div>
    </body>
  </html>`;

  mainWindow.loadURL(
    "data:text/html;charset=utf-8," + encodeURIComponent(splashHtml)
  );

  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    if (url.startsWith(`http://127.0.0.1:${backendPort}`)) {
      return { action: "allow" };
    }
    shell.openExternal(url);
    return { action: "deny" };
  });

  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

app.whenReady().then(async () => {
  try {
    backendPort = await getFreePort();
    createWindow();
    startBackend(backendPort);
    await waitForBackend(backendPort);
    if (mainWindow && !mainWindow.isDestroyed()) {
      await mainWindow.loadURL(`http://127.0.0.1:${backendPort}`);
    }
  } catch (err) {
    dialog.showErrorBox(
      "Startup Error",
      `Could not start Panda Image Scrapper:\n\n${err.message}`
    );
    stopBackend();
    app.quit();
  }
});

app.on("before-quit", () => {
  isQuitting = true;
  stopBackend();
});

app.on("window-all-closed", () => {
  stopBackend();
  app.quit();
});
