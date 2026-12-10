import 'package:material_ui/material_ui.dart';

/// Design tokens v2 "Earth & Botanical" (docs/design-system.md). Light theme only.
abstract final class Palette {
  static const canvas = Color(0xFFFAF9F5);
  static const surface = Color(0xFFF2EFE9);
  static const raised = Color(0xFFFFFFFF);
  static const muted = Color(0xFFECE8E0);
  static const line = Color(0xFFE2DDD3);
  static const lineStrong = Color(0xFF8C877B);
  static const ink = Color(0xFF181C18);
  static const inkSecondary = Color(0xFF525B52);
  static const inkTertiary = Color(0xFF646B63);
  static const primary = Color(0xFF1B4332);
  static const primaryHover = Color(0xFF143326);
  static const onPrimary = Color(0xFFFAF9F5);
  static const accent = Color(0xFFC26D1F);
  static const accentInk = Color(0xFF8A4A12);
  static const accentTint = Color(0xFFF6E7D8);
  static const focus = Color(0xFFB5611A);
}

/// Status colours: fg / bg / border (design-system §1.3).
enum Tone {
  ok(Color(0xFF1B4332), Color(0xFFE3EEE6), Color(0xFFB7D3C0)),
  warning(Color(0xFF8A4A12), Color(0xFFF8EBDD), Color(0xFFE9C9A6)),
  error(Color(0xFFA3271B), Color(0xFFF9E6E2), Color(0xFFEBBDB5)),
  info(Color(0xFF1F4E6B), Color(0xFFE4EEF3), Color(0xFFB9D2DF)),
  neutral(Color(0xFF525B52), Color(0xFFECE8E0), Color(0xFFD9D3C7));

  const Tone(this.fg, this.bg, this.border);
  final Color fg;
  final Color bg;
  final Color border;
}

abstract final class Space {
  static const s1 = 4.0, s2 = 8.0, s3 = 12.0, s4 = 16.0, s5 = 20.0, s6 = 24.0, s8 = 32.0;
}

abstract final class Radii {
  static const xl = Radius.circular(12);
  static const xxl = Radius.circular(16);
  static const xxxl = Radius.circular(24);
}
