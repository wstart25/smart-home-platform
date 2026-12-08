# المعمارية

```
[ابلكيشن Flutter] --(شبكة البيت)--> [الهب: Home Assistant + smart_hub]
        |                                   |
        +------(من بره البيت)---> [السحابة] <---(اتصال صادر من الهب)
```

- **الهب**: Home Assistant OS على PC للتجربة، والمنتج النهائي غالبا Raspberry Pi 5.
  الربط بالبراندات بالإضافات الجاهزة: Hikvision (ISAPI)، EZVIZ، TP-Link/Tapo، Tuya (محلي)، ONVIF للكاميرات.
- **smart_hub**: طبقة تحويل. بتحول أجهزة HA لنموذج موحد:
  `device { id, name, brand, model, room, capabilities[], entities[] }`
  وبتنفذ أوامر من قائمة مسموحة بس (on/off، فتح/قفل، snapshot...).
- **السحابة**: multi-tenant. `organization` (شركة تركيب أو عميل فردي) ← `home` ← `hub`.
  المستخدمين ليهم أدوار: owner / admin / technician / member. الفني يشوف البيوت اللي متعين عليها بس.
  باسوردات الكاميرات ما بتطلعش من الهب أبدا.
- **الفيديو**: go2rtc على الهب (RTSP → WebRTC)، والسحابة TURN احتياطي بس.

## قرارات مفتوحة
- محرك الهب: فوق Home Assistant (الحالي) ولا من الصفر.
- هاردوير المنتج النهائي.
- لغة السحابة النهائية (Node.js مبدئيا).
