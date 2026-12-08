import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_home_app/main.dart';

void main() {
  testWidgets('starts in Arabic (RTL) and switches to English', (tester) async {
    await tester.pumpWidget(const SmartHomeApp());
    await tester.pumpAndSettle();
    expect(find.text('الاتصال بالهب'), findsOneWidget);
    expect(Directionality.of(tester.element(find.text('اتصال'))), TextDirection.rtl);

    await tester.tap(find.byIcon(Icons.language));
    await tester.pumpAndSettle();
    await tester.tap(find.text('English'));
    await tester.pumpAndSettle();
    expect(find.text('Connect to hub'), findsOneWidget);
    expect(Directionality.of(tester.element(find.text('Connect'))), TextDirection.ltr);
  });
}
