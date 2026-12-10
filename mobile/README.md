# Mobile app (Flutter)

Flutter 3.50 · Riverpod 3 · go_router · Dio client generated from `backend/openapi.json`
(`packages/storefront_api`, never edited by hand). Design tokens: `docs/design-system.md`.

What works: browse and search the catalog, categories and sorting, product page (pack sizes,
specs, related), email-OTP sign-in with tokens in the phone's secure storage, the cart, checkout
(address book, Cash on Delivery or online payment through the simulated gateway in a browser tab),
order history and order detail (GST split, payment state, Pay now, Cancel).

---

## Run it on your Android phone (from Ubuntu)

iPhones need a Mac with Xcode to build; on Ubuntu you can only run the **Android** app.

### One-time setup (about 30–45 minutes, mostly downloads)

1. **Flutter** is already installed in `~/development/flutter`. Put it on your PATH:
   ```bash
   echo 'export PATH="$HOME/development/flutter/bin:$PATH"' >> ~/.bashrc
   source ~/.bashrc
   flutter --version          # should print Flutter 3.50.x
   ```
2. **Android SDK**: the easiest way is Android Studio (it installs the SDK for you):
   ```bash
   sudo snap install android-studio --classic
   android-studio
   ```
   In the first-run wizard choose **Standard** and let it download everything (SDK goes to
   `~/Android/Sdk`). You can close Android Studio afterwards; you don't need it to run the app.
3. **Accept the Android licences** (you must read and accept these yourself):
   ```bash
   flutter doctor --android-licenses
   flutter doctor              # Android toolchain should now show a green tick
   ```
   `flutter doctor` may complain about Chrome/Linux desktop/Xcode: you can ignore those.
4. **Prepare the phone** (once):
   - Settings → About phone → tap **Build number** 7 times → "You are now a developer".
   - Settings → System → Developer options → turn on **USB debugging**.
   - Connect the phone with a USB **data** cable. On the phone, allow
     "**Allow USB debugging?**" (tick "Always allow from this computer").
   - Check: `adb devices` should list your phone as `device`.
     If it says `no permissions`: `sudo apt install android-sdk-platform-tools-common`, then
     unplug and replug the cable. If it says `unauthorized`, accept the prompt on the phone.
     (`adb` lives in `~/Android/Sdk/platform-tools`; add it to PATH the same way as Flutter if
     the command is not found.)

### Every time you want to try the app

Terminal 1, the API (sign-in codes are printed here):
```bash
cd /var/www/html/Product-selling-app && docker compose up -d
cd backend && .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Terminal 2, the app:
```bash
cd /var/www/html/Product-selling-app/mobile
adb reverse tcp:8000 tcp:8000   # the phone's 127.0.0.1:8000 now reaches this computer's API
flutter run                     # first build takes 3–10 minutes; later ones are fast
```

The app opens on the phone. In the `flutter run` terminal: **r** = hot reload after code
changes, **R** = restart, **q** = quit (the app stays installed on the phone).

`adb reverse` works over the USB cable only for the current connection: run it again after
replugging. Nothing is exposed on your Wi-Fi network this way.

### Troubleshooting

| Problem | Fix |
|---|---|
| "Can't reach the server…" in the app | Is the API running (terminal 1)? Run `adb reverse tcp:8000 tcp:8000` again. |
| `No supported devices connected` | `adb devices`: cable, USB debugging, and accept the prompt on the phone. |
| Gradle build is very slow or runs out of memory | Close other heavy apps; the first build downloads a lot. |
| Sign-in code never arrives | Locally the code is printed in terminal 1 (`DEV EMAIL OTP …`), unless you set up SMTP. |

---

## Development

```bash
flutter analyze && flutter test     # must pass before committing
./tool/gen_api.sh                   # after any backend/openapi.json change (needs Java + Node)
```

- API base URL: `--dart-define=API_BASE_URL=http://127.0.0.1:8000` (default). Debug builds allow
  plain HTTP for this; release builds are HTTPS-only.
- Tokens: `flutter_secure_storage` (Keystore/Keychain). On `401 token_expired` the Dio
  interceptor refreshes once (queued, so parallel calls share one refresh) and retries.
- Layout: `lib/core` (config, API client, auth, theme tokens), `lib/features/<feature>`.
