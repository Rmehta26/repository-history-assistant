# Android app setup

Kotlin + Jetpack Compose (Material 3), MVVM, Retrofit + OkHttp (including SSE streaming) and DataStore. It uses the same REST/SSE API as the web dashboard; no business logic lives in the app.

**Status:** the source was written in a cloud sandbox without the Android SDK, so it has **not been compiled yet**. The first build in Android Studio is the verification step. Fix any compile error it reports, and record the result in CHECKLIST.md.

## Screens
- **Login / Create account**, with an editable server URL.
- **Ask:** streamed answers, citation chips. Tap a chip to open a bottom sheet with the evidence text and "Open on GitHub"; 👍/👎 feedback.
- **Commits:** indexed timeline, filterable by file.
- **Index:** knowledge-base status, recent jobs, "Update now".
- **Settings:** server URL and log out.

## Run on the emulator (Windows)
1. Install **Android Studio** (it bundles JDK 17). In SDK Manager, install Android 14 (API 34) and an emulator image.
2. Start the backend: `podman compose -f compose.yaml -f compose.dev.yaml up -d`. The API is on `127.0.0.1:8000`, which the emulator sees as **`http://10.0.2.2:8000/`** (the default debug URL).
3. In Android Studio, choose **File → Open** and select the `android/` folder. If it asks for a Gradle wrapper, accept. It uses Gradle 8.9 from `gradle/wrapper/gradle-wrapper.properties`; to create the wrapper scripts from a terminal, run `gradle wrapper --gradle-version 8.9`.
4. Run the **app** configuration on an emulator. Register or sign in, then ask a question.
5. Unit tests: right-click `app/src/test` → Run, or run `./gradlew testDebugUnitTest`.

## Release build for the live server
1. In `app/build.gradle.kts`, set the release `DEFAULT_BASE_URL` to `https://<your-domain>/`. You can also change it in the app's Settings screen.
2. Choose **Build → Generate Signed App Bundle / APK**. Keep the keystore out of git.
3. Release builds allow **HTTPS only** (`network_security_config.xml`). Debug builds allow cleartext only to `10.0.2.2` and `localhost`.

## Security notes
- Tokens are stored in app-private DataStore, and `allowBackup=false` keeps them out of device backups. Access tokens are short-lived, and refresh happens automatically on a 401.
- No API keys are in the APK. LLM and GitHub keys stay on the server.
