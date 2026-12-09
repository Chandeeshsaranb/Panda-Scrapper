$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

python -m PyInstaller --version *> $null
if ($LASTEXITCODE -ne 0) {
  Write-Host "Installing Python build dependencies..."
  python -m pip install -r "$Root\requirements.txt" pyinstaller
  if ($LASTEXITCODE -ne 0) {
    throw "Failed to install Python dependencies"
  }
}

Write-Host "Building embedded Python backend with PyInstaller..."
python -m PyInstaller `
  --noconfirm `
  --clean `
  --onedir `
  --name panda-backend `
  --distpath "$Root\dist-python" `
  --workpath "$Root\build-python" `
  --specpath "$Root\build-python" `
  --add-data "$Root\templates;templates" `
  --add-data "$Root\static;static" `
  --hidden-import scraper `
  --hidden-import image_filters `
  --collect-all rapidocr_onnxruntime `
  --collect-all playwright `
  "$Root\app.py"

if ($LASTEXITCODE -ne 0) {
  throw "PyInstaller build failed with exit code $LASTEXITCODE"
}

$PlaywrightSrc = Join-Path $env:LOCALAPPDATA "ms-playwright"
$PlaywrightDst = Join-Path $Root "dist-playwright"

if (Test-Path $PlaywrightDst) {
  Remove-Item -Recurse -Force $PlaywrightDst
}
New-Item -ItemType Directory -Path $PlaywrightDst | Out-Null

if (Test-Path $PlaywrightSrc) {
  Write-Host "Copying Playwright browser binaries from $PlaywrightSrc..."
  Get-ChildItem $PlaywrightSrc -Directory | Where-Object {
    $_.Name -match "^(chromium|chromium_headless_shell|ffmpeg|winldd)-"
  } | ForEach-Object {
    Write-Host "  Copying $($_.Name)..."
    Copy-Item -Recurse -Force $_.FullName (Join-Path $PlaywrightDst $_.Name)
  }
} else {
  Write-Host "No local ms-playwright folder found; app will fall back to system Edge/Chrome."
}

Write-Host "Embedded Python backend ready at $Root\dist-python\panda-backend"
