/// Build-time settings: `flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000`.
///
/// On a USB-connected Android phone, `adb reverse tcp:8000 tcp:8000` makes the phone's
/// 127.0.0.1:8000 reach the API on this computer, so the default works unchanged.
class AppConfig {
  static const apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://127.0.0.1:8000',
  );
  static const brandName = String.fromEnvironment('BRAND_NAME', defaultValue: 'Our store');
}
