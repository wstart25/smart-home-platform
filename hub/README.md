# Hub: إضافة `smart_hub` لـ Home Assistant

## الـ API (WebSocket على `ws://<hub>:8123/api/websocket` بعد auth)

| الأمر | بيعمل إيه |
|---|---|
| `{"type":"smart_hub/info"}` | نسخة الـ API والمحرك واسم الهب |
| `{"type":"smart_hub/devices"}` | كل الأجهزة بالنموذج الموحد (البراند، الأوضة، الإمكانيات، الحالة) |
| `{"type":"smart_hub/rooms"}` | الأوض |
| `{"type":"smart_hub/command","entity_id":"switch.plug","command":"turn_on","params":{}}` | أمر من القائمة المسموحة بس (`const.py` → `COMMANDS`) |
| `{"type":"smart_hub/subscribe"}` | تحديثات حالة لحظية للأجهزة |

## الاختبارات

```bash
python -m venv .venv && . .venv/bin/activate
pip install pytest-homeassistant-custom-component
cd hub && pytest
```
