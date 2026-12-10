import 'package:google_fonts/google_fonts.dart';
import 'package:material_ui/material_ui.dart';

import 'tokens.dart';

/// Fraunces for display, Inter for UI (design-system §2). Tabular figures for prices.
TextStyle display(double size, {Color color = Palette.ink}) => GoogleFonts.fraunces(
  fontSize: size,
  fontWeight: FontWeight.w600,
  letterSpacing: -0.02 * size,
  height: 1.15,
  color: color,
);

const tabular = [FontFeature.tabularFigures()];

ThemeData buildTheme() {
  final scheme = ColorScheme.fromSeed(
    seedColor: Palette.primary,
    brightness: Brightness.light,
  ).copyWith(
    primary: Palette.primary,
    onPrimary: Palette.onPrimary,
    secondary: Palette.accent,
    surface: Palette.canvas,
    onSurface: Palette.ink,
    onSurfaceVariant: Palette.inkSecondary,
    surfaceContainerLowest: Palette.raised,
    surfaceContainerLow: Palette.surface,
    surfaceContainer: Palette.surface,
    surfaceContainerHigh: Palette.muted,
    outline: Palette.lineStrong,
    outlineVariant: Palette.line,
    error: Tone.error.fg,
  );
  final text = GoogleFonts.interTextTheme().apply(bodyColor: Palette.ink, displayColor: Palette.ink);
  const shape = RoundedRectangleBorder(borderRadius: BorderRadius.all(Radii.xl));
  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: Palette.canvas,
    textTheme: text,
    appBarTheme: AppBarTheme(
      backgroundColor: Palette.canvas,
      foregroundColor: Palette.ink,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      scrolledUnderElevation: 1,
      titleTextStyle: display(22),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: Palette.primary,
        foregroundColor: Palette.onPrimary,
        minimumSize: const Size(48, 48),
        shape: shape,
        textStyle: text.titleSmall?.copyWith(fontWeight: FontWeight.w600),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        foregroundColor: Palette.ink,
        minimumSize: const Size(48, 48),
        side: const BorderSide(color: Palette.lineStrong),
        shape: shape,
      ),
    ),
    inputDecorationTheme: const InputDecorationTheme(
      filled: true,
      fillColor: Palette.raised,
      border: OutlineInputBorder(borderRadius: BorderRadius.all(Radii.xl)),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.all(Radii.xl),
        borderSide: BorderSide(color: Palette.lineStrong),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.all(Radii.xl),
        borderSide: BorderSide(color: Palette.focus, width: 2),
      ),
    ),
    chipTheme: const ChipThemeData(
      backgroundColor: Palette.raised,
      selectedColor: Palette.primary,
      side: BorderSide(color: Palette.line),
      shape: StadiumBorder(),
    ),
    navigationBarTheme: const NavigationBarThemeData(
      backgroundColor: Palette.canvas,
      indicatorColor: Palette.muted,
      surfaceTintColor: Colors.transparent,
    ),
    dividerTheme: const DividerThemeData(color: Palette.line, space: 1),
  );
}
