# Smart Home Platform

منصة سمارت هوم: جهاز هب في البيت + ابلكيشن موبايل وويندوز + سحابة للوصول عن بعد ولوحة تحكم لشركات التركيب.

## الأجزاء

| المجلد | إيه هو | اللغة |
|---|---|---|
| `hub/` | إضافة `smart_hub` جوه Home Assistant: بتجمع كل الأجهزة (Hikvision, EZVIZ, Tapo, Tuya) في API موحد | Python |
| `cloud/` | السحابة: حسابات، شركات تركيب وفنيين، ربط الهب بالبيت، إشعارات | Node.js + Postgres |
| `app/` | الابلكيشن بالعربي (أندرويد، iOS، ويندوز) | Flutter |
| `docs/` | المعمارية والقرارات | Markdown |

## الفكرة الأساسية

Home Assistant هو محرك ربط الأجهزة بس. الابلكيشن والسحابة بيكلموا API بتاعنا (`smart_hub/*` على WebSocket)،
مش entities بتاعة HA مباشرة، فلو غيرنا المحرك بعدين الباقي مش هيتأثر. التفاصيل في [docs/architecture.md](docs/architecture.md).

## تشغيل إضافة الهب على Home Assistant

1. انسخ `hub/custom_components/smart_hub` لمجلد `/config/custom_components/` على الجهاز (من إضافة Samba أو File editor أو SSH).
2. اعمل Restart لـ Home Assistant.
3. Settings > Devices & services > Add integration > **Smart Hub**.
4. اختبرها من Developer tools أو بأي WebSocket client بالأوامر اللي في [hub/README.md](hub/README.md).
