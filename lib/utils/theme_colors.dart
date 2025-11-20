import 'package:flutter/material.dart';

class ThemeColors {
  static final Map<String, ThemeData> _themes = {
    'red': ThemeData.from(colorScheme: ColorScheme.dark(primary: Colors.red, secondary: Colors.redAccent, surface: const Color(0xFF1E1E1E))),
    'blue': ThemeData.from(colorScheme: ColorScheme.dark(primary: Colors.blue, secondary: Colors.blueAccent, surface: const Color(0xFF1E1E1E))),
    'green': ThemeData.from(colorScheme: ColorScheme.dark(primary: Colors.green, secondary: Colors.greenAccent, surface: const Color(0xFF1E1E1E))),
    'purple': ThemeData.from(colorScheme: ColorScheme.dark(primary: Colors.purple, secondary: Colors.purpleAccent, surface: const Color(0xFF1E1E1E))),
  };

  static ThemeData getTheme(String themeName) {
    return _themes[themeName] ?? _themes['red']!;
  }

  static Color getBreakColor() => Colors.orange;
}
