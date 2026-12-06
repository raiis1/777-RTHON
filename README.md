# 🌊 𝟕𝟕𝟕 RTHON — @Source_R777 Official Edition

> منظومة **𝟕𝟕𝟕 RTHON** الرسمية — نسخة **TRalls** المطوّرة والآمنة، مبنية بـ **Python 3.10+** و**Telethon MTProto**، وجاهزة للنشر الفوري على **GitHub** و**Linux VPS**.

- 📢 **القناة الرسمية:** [@Source_R777](https://t.me/Source_R777)
- 👨‍💻 **المطور الحصري:** `@QQCQQC`
- 📦 **الحزمة البرمجية:** `rthon`
- 🖼️ **أصول الهوية والصور:** `TRalls/media/` و`rthon/assets/`

---

## أبرز ما تم إنجازه في هذه النسخة

- ✅ **توحيد كامل للهوية والحقوق (100%):**
  - تحويل الحزمة البرمجية بالكامل إلى `rthon/` وإعادة تسمية مجلد الهوية والوسائط إلى `TRalls/media/`.
  - حصر صلاحيات وحقوق المطور بالكامل في حساب المطور **`@QQCQQC`** فقط (وإزالة جميع معرفات وقنوات المطورين القدامى).
  - إنشاء صور وهوية بصرية جديدة خاصة بـ **777 RTHON | @Source_R777** (`logo_tralls.jpg`, `log_group.jpg`, `storage_group.jpg`, `banner_777.jpg`) واستبدال جميع الصور وفيديوهات السورس القديم.
- ✅ **إغلاق الثغرات الأمنية الحرجة:**
  - إزالة الأبواب الخلفية المخفية بـ Base64 (`ImportChatInviteRequest`) والاشتراكات الإجبارية الصامتة في `startup.py` و7 ملفات أخرى.
  - استبدال `exec()` الخطرة في `rthon/plugins/الحاسبة.py` بمحرك رياضي آمن يعتمد على AST.
  - إزالة `checkplugins()` التي كانت تعدّل ملفات `.py` تلقائياً أثناء التشغيل.
  - إزالة `os.system` و`eval()` غير الآمنة وإصلاح أخطاء برمجية في `حساب العمر.py` و`بوت الحمايه.py` و`inlinebot.py`.
- ✅ **جاهز للنشر على GitHub:** يضم `.gitignore` محكم لمنع تسريب `.env` أو الجلسات، و`.env.example` نظيف، و`Dockerfile` حديث، وGitHub Actions CI.

---

## هيكل المشروع

```text
777-RTHON/
├── rthon/                 # الحزمة الرئيسية (النواة، المساعد، قواعد البيانات، وجميع الـ 86 إضافة)
├── TRalls/media/          # الصور والهوية البصرية الرسمية لـ 777 RTHON | @Source_R777
├── docs/                  # تقارير التدقيق الجنائي ومصفوفة الأوامر الكاملة
├── tests/                 # اختبارات التحقق الآلي (Syntax + Branding + Security)
├── .github/workflows/     # فحص آلي على GitHub Actions
├── .env.example           # قالب الإعدادات (انسخه إلى .env محلياً ولا ترفعه)
├── .gitignore             # حماية الأسرار والجلسات وقواعد البيانات
├── Dockerfile             # تشغيل معزول وآمن على Python 3.11
├── requirements.txt       # المتطلبات الأساسية المنقّحة
└── README.md
```

---

## التشغيل السريع على Linux

```bash
cp .env.example .env
# عدّل ملف .env وأضف APP_ID و API_HASH و STRING_SESSION و TG_BOT_TOKEN
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m rthon
```

---

## الترخيص

مرخّص بموجب **GNU Affero General Public License v3.0 (AGPL-3.0)** كما هو موضح في ملف `LICENSE`.
