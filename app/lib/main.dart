import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';

import 'l10n/app_localizations.dart';
import 'screens/connect_screen.dart';

void main() => runApp(const SmartHomeApp());

/// Root widget. Supported languages come from the ARB files in lib/l10n:
/// adding a language = adding one app_xx.arb file, nothing else.
class SmartHomeApp extends StatefulWidget {
  const SmartHomeApp({super.key});

  static void setLocale(BuildContext context, Locale? locale) =>
      context.findAncestorStateOfType<_SmartHomeAppState>()!._setLocale(locale);

  @override
  State<SmartHomeApp> createState() => _SmartHomeAppState();
}

class _SmartHomeAppState extends State<SmartHomeApp> {
  Locale? _locale = const Locale('ar'); // Arabic by default; null = follow the phone.

  void _setLocale(Locale? locale) => setState(() => _locale = locale);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      onGenerateTitle: (c) => AppLocalizations.of(c)!.appTitle,
      locale: _locale,
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      theme: ThemeData(colorSchemeSeed: Colors.teal, useMaterial3: true),
      home: const ConnectScreen(),
    );
  }
}
