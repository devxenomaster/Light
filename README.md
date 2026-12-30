# Demon Slayer: Infinity Castle (Mugenjo) — Android app

This Android wrapper packages the supplied game HTML without editing its contents. The build reconstructs the original HTML from the compressed payload and verifies its SHA-256 before packaging it as an app asset.

## Build
The GitHub Actions workflow **Build Infinity Castle APK** builds a debug APK on every push to `main` and can also be started manually from the Actions tab. Download the `Infinity-Castle-Android-APK` artifact from a completed run.

## Android app behavior
- Opens the game in a full-screen, hardware-accelerated Android WebView.
- Uses `WebViewAssetLoader` so ES modules and the game's import map run from a secure HTTPS-style local origin.
- Keeps the game source unchanged; Three.js, Tailwind and Google Fonts remain remote CDN dependencies, so an internet connection is required.
- The game's **Load .GLB** control opens Android's document picker. No broad storage permission is requested; only `INTERNET` is declared in the manifest.
- Device orientation remains automatic so the game's responsive portrait/landscape HUD can work.
