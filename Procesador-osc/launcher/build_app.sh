#!/usr/bin/env bash
#
# build_app.sh — construye AYANAMI.app y lo deja en el escritorio
#
# Pasos:
#   1. Genera el PNG del icono (si no existe)
#   2. Convierte a iconset con 10 resoluciones (16-1024px @ 1x y 2x)
#   3. Compila iconset → AYANAMI.icns con iconutil
#   4. Arma el bundle AYANAMI.app/ con estructura macOS estándar
#   5. Copia el .app al escritorio del usuario
#
# Idempotente: puedes correrlo cuantas veces quieras, sobrescribe lo viejo.

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$HERE")"           # .../Procesador-osc
PYTHON_BIN="/opt/miniconda3/bin/python"
APP_NAME="AYANAMI"
DESKTOP="$HOME/Desktop"

echo "🎨 1. Generando icono PNG…"
"$PYTHON_BIN" "$HERE/generate_icon.py"

echo "🧩 2. Construyendo iconset…"
ICON_PNG="$HERE/${APP_NAME}_icon_1024.png"
ICONSET="$HERE/${APP_NAME}.iconset"
rm -rf "$ICONSET"
mkdir -p "$ICONSET"

# macOS espera estas 10 resoluciones específicas
sips -z 16   16   "$ICON_PNG" --out "$ICONSET/icon_16x16.png"        >/dev/null
sips -z 32   32   "$ICON_PNG" --out "$ICONSET/icon_16x16@2x.png"     >/dev/null
sips -z 32   32   "$ICON_PNG" --out "$ICONSET/icon_32x32.png"        >/dev/null
sips -z 64   64   "$ICON_PNG" --out "$ICONSET/icon_32x32@2x.png"     >/dev/null
sips -z 128  128  "$ICON_PNG" --out "$ICONSET/icon_128x128.png"      >/dev/null
sips -z 256  256  "$ICON_PNG" --out "$ICONSET/icon_128x128@2x.png"   >/dev/null
sips -z 256  256  "$ICON_PNG" --out "$ICONSET/icon_256x256.png"      >/dev/null
sips -z 512  512  "$ICON_PNG" --out "$ICONSET/icon_256x256@2x.png"   >/dev/null
sips -z 512  512  "$ICON_PNG" --out "$ICONSET/icon_512x512.png"      >/dev/null
cp "$ICON_PNG" "$ICONSET/icon_512x512@2x.png"

echo "📦 3. Compilando .icns…"
ICNS="$HERE/${APP_NAME}.icns"
iconutil -c icns "$ICONSET" -o "$ICNS"

echo "🏗  4. Armando bundle ${APP_NAME}.app…"
APP="$HERE/${APP_NAME}.app"
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS"
mkdir -p "$APP/Contents/Resources"

# ── Info.plist ────────────────────────────────────────────────────────────
cat > "$APP/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>${APP_NAME}</string>
    <key>CFBundleDisplayName</key>
    <string>${APP_NAME}</string>
    <key>CFBundleIdentifier</key>
    <string>cl.biomechanics.ayanami</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleSignature</key>
    <string>????</string>
    <key>CFBundleExecutable</key>
    <string>${APP_NAME}</string>
    <key>CFBundleIconFile</key>
    <string>${APP_NAME}.icns</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>LSUIElement</key>
    <false/>
    <key>NSAppleEventsUsageDescription</key>
    <string>AYANAMI necesita controlar Terminal para abrir su sesión interactiva.</string>
</dict>
</plist>
EOF

# ── Ejecutable lanzador ───────────────────────────────────────────────────
# Es un wrapper bash que abre Terminal y corre ayanami.py dentro.
# Mantiene la ruta del proyecto Y la ruta de Python explícitas para que
# funcione aunque el shell del usuario no tenga conda activado.
cat > "$APP/Contents/MacOS/${APP_NAME}" <<EOF
#!/bin/bash
# Lanzador de AYANAMI · biomechanics.cl

AYANAMI_DIR="${PROJECT_DIR}"
PYTHON_BIN="${PYTHON_BIN}"

# Validaciones — si algo falla, mostrar diálogo nativo en vez de fallar en silencio.
if [ ! -f "\$AYANAMI_DIR/ayanami.py" ]; then
    osascript -e "display dialog \"No encuentro ayanami.py en:\\n\$AYANAMI_DIR\\n\\nMueve el repo o edita el ejecutable dentro de AYANAMI.app/Contents/MacOS/AYANAMI\" buttons {\"OK\"} default button \"OK\" with title \"AYANAMI\" with icon stop"
    exit 1
fi

if [ ! -x "\$PYTHON_BIN" ]; then
    osascript -e "display dialog \"No encuentro Python en:\\n\$PYTHON_BIN\\n\\nInstalá miniconda o editá el ejecutable dentro de AYANAMI.app/Contents/MacOS/AYANAMI\" buttons {\"OK\"} default button \"OK\" with title \"AYANAMI\" with icon stop"
    exit 1
fi

# Abrir Terminal con AYANAMI corriendo
osascript <<APPLESCRIPT
tell application "Terminal"
    activate
    do script "cd '\$AYANAMI_DIR' && '\$PYTHON_BIN' ayanami.py"
end tell
APPLESCRIPT
EOF
chmod +x "$APP/Contents/MacOS/${APP_NAME}"

# ── Icono ─────────────────────────────────────────────────────────────────
cp "$ICNS" "$APP/Contents/Resources/${APP_NAME}.icns"

echo "🚀 5. Copiando al escritorio…"
rm -rf "$DESKTOP/${APP_NAME}.app"
cp -R "$APP" "$DESKTOP/${APP_NAME}.app"

# Forzar a Finder que refresque el icono (a veces cachea el genérico)
touch "$DESKTOP/${APP_NAME}.app"
/usr/bin/SetFile -a C "$DESKTOP/${APP_NAME}.app" 2>/dev/null || true

echo ""
echo "✅ Listo. AYANAMI.app está en tu escritorio."
echo ""
echo "   Doble-click → abre Terminal y corre AYANAMI."
echo "   El bundle apunta a:"
echo "     proyecto: $PROJECT_DIR"
echo "     python:   $PYTHON_BIN"
echo ""
echo "   Si cambias el repo de lugar, vuelve a correr este script."
