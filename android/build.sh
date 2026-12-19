#!/usr/bin/env bash
# Compila el APK sin Gradle. Necesita JDK 11+ y, del SDK de Android: build-tools y la plataforma android-34.
#   ANDROID_BUILD_TOOLS=/ruta/build-tools/34.0.0  ANDROID_JAR=/ruta/platforms/android-34/android.jar  ./build.sh
# Firma con KEYSTORE (si no existe, crea una clave nueva en build/). Para poder actualizar la app
# sin desinstalarla hay que firmar siempre con la misma clave: guardala.
set -euo pipefail
cd "$(dirname "$0")"
BT="${ANDROID_BUILD_TOOLS:?definir ANDROID_BUILD_TOOLS}"
JAR="${ANDROID_JAR:?definir ANDROID_JAR}"
KEYSTORE="${KEYSTORE:-build/ultra-release.jks}"
KEYPASS="${KEYPASS:-ultracompresor}"
mkdir -p build
find build -mindepth 1 -maxdepth 1 ! -name '*.jks' -exec rm -r {} +
mkdir -p build/obj build/assets/www build/gen

# 1) La app web va dentro del APK (el service worker no hace falta acá)
cp -r ../mobile/index.html ../mobile/css ../mobile/js ../mobile/vendor ../mobile/icons build/assets/www/
rm -f build/assets/www/vendor/README.md

# 2) Recursos y manifiesto
"$BT/aapt2" compile --dir res -o build/res.zip
"$BT/aapt2" link -o build/base.apk -I "$JAR" --manifest AndroidManifest.xml -A build/assets --java build/gen build/res.zip

# 3) Código
javac -nowarn -source 11 -target 11 -cp "$JAR" -d build/obj $(find src build/gen -name '*.java')
(cd build/obj && zip -q -r ../classes.jar .)
"$BT/d8" --release --min-api 29 --lib "$JAR" --output build build/classes.jar
(cd build && zip -q -j base.apk classes.dex)

# 4) Alinear y firmar
"$BT/zipalign" -f 4 build/base.apk build/aligned.apk
if [ ! -f "$KEYSTORE" ]; then
  keytool -genkeypair -keystore "$KEYSTORE" -storepass "$KEYPASS" -keypass "$KEYPASS" -alias ultra \
    -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Ultra Compresor" >/dev/null 2>&1
fi
"$BT/apksigner" sign --ks "$KEYSTORE" --ks-pass "pass:$KEYPASS" --out build/UltraCompresor.apk build/aligned.apk
"$BT/apksigner" verify build/UltraCompresor.apk
ls -la build/UltraCompresor.apk
