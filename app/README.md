# الابلكيشن (Flutter)

عربي وإنجليزي من البداية، والعربي هو الافتراضي (الاتجاه من اليمين للشمال تلقائي).

- النصوص كلها في `lib/l10n/app_en.arb` و `lib/l10n/app_ar.arb`.
- **إضافة لغة جديدة:** انسخ `app_en.arb` لـ `app_xx.arb` وترجمه، وبس. بتظهر تلقائي في `supportedLocales`.
- `lib/hub/hub_client.dart` هو الطبقة الوحيدة اللي بتكلم الهب، فلما نضيف الوصول من بره عن طريق السحابة هنغير الكلاس ده بس.

## التشغيل

```bash
cd app
flutter create . --platforms=android,ios,windows --project-name smart_home_app   # أول مرة بس
flutter pub get
flutter run
```

للاتصال بالهب: من Home Assistant > البروفايل بتاعك > Security > Long-lived access tokens، اعمل token وحطه في الابلكيشن.
