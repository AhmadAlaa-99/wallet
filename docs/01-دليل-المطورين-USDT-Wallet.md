# دليل المطورين — محفظة الليرة السورية / الدولار
## Laravel (Backend) + تطبيق موبايل + Vue.js (لوحة التحكم فقط)

**الإصدار:** 1.1  
**التاريخ:** يوليو 2026  
**الغرض:** وثيقة تقنية موجهة لفريق التطوير — لا تحتوي على كود، بل على الأفكار المعمارية، المتطلبات، التكاملات، والموافقات المطلوبة.

---

## 1. نظرة عامة على المشروع

### 1.1 ما هو المشروع؟
منصة محفظة مالية **بالعملات التقليدية (Fiat)** تدعم **الليرة السورية (SYP)** و**الدولار الأمريكي (USD)**، تتيح للمستخدمين عبر **تطبيق موبايل**:
- **عرض** الأرصدة بالليرة والدولار
- **استقبال** الأموال (إيداع)
- **إرسال** الأموال (تحويل لمستخدم آخر أو سحب خارجي)
- **متابعة** سجل المعاملات

**لا يوجد دعم لعملات رقمية (Crypto) في المرحلة الحالية** — لا USDT ولا Bitcoin ولا غيرها.

**لا يوجد تداول أو صرف بين العملات** في النطاق الأولي — فقط إدارة رصيد كل عملة على حدة.

### 1.2 توزيع الواجهات

| الواجهة | التقنية | الجمهور | الغرض |
|---------|---------|---------|-------|
| **تطبيق المستخدم** | موبايل (iOS + Android) | المستخدم النهائي | التسجيل، المحفظة، الإيداع، الإرسال، السجل |
| **لوحة التحكم** | Vue.js 3 (SPA ويب) | المشرفون والإدارة | إدارة المستخدمين، المعاملات، الموافقات، التقارير |
| **الخادم** | Laravel 11 (REST API) | — | منطق الأعمال، الأمان، قاعدة البيانات |

> **ملاحظة معمارية:** Vue.js **ليس** واجهة المستخدم النهائي. لا يوجد موقع ويب عام للمستخدمين في المرحلة الأولى.

### 1.3 نطاق المشروع (Scope)

| ضمن النطاق | خارج النطاق |
|------------|-------------|
| تطبيق موبايل (iOS + Android) للمستخدمين | موقع ويب للمستخدمين النهائيين |
| محفظة بالليرة السورية والدولار | عملات رقمية (USDT, BTC, ETH, …) |
| تسجيل ودخول المستخدمين | تداول أو صرف بين العملات |
| إيداع وسحب وتحويل داخلي | شراء عملات ببطاقة ائتمان |
| سجل المعاملات | تطبيق ويب للمستخدم (مرحلة لاحقة إن لزم) |
| لوحة تحكم إدارية (Vue.js) | Staking أو استثمار |
| إشعارات (Push + بريد) | دعم عملات إضافية غير SYP/USD |
| KYC والتحقق من الهوية | |

### 1.4 العملات المدعومة

| العملة | الرمز | ملاحظات |
|--------|-------|---------|
| **الليرة السورية** | SYP | العملة المحلية الأساسية |
| **الدولار الأمريكي** | USD | عملة ثانية للتعاملات الدولية |

كل مستخدم يملك **رصيدين منفصلين** (حساب SYP وحساب USD) ضمن نفس المحفظة.

---

## 2. المعمارية التقنية (Architecture)

### 2.1 هيكل النظام العام

```
┌─────────────────────────────────────────────────────────────┐
│              المستخدم النهائي — تطبيق موبايل                 │
│         (iOS / Android — Flutter أو React Native)           │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTPS / REST API
┌────────────────────────▼────────────────────────────────────┐
│                  Laravel Backend API                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │
│  │ Auth     │ │ Wallet   │ │ Tx       │ │ Notification │  │
│  │ Module   │ │ Module   │ │ Module   │ │ Module       │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────┘  │
└────────┬───────────────┬──────────────────┬─────────────────┘
         │               │                  │
    ┌────▼────┐    ┌─────▼─────┐     ┌─────▼─────┐
    │ MySQL/  │    │ Redis     │     │ Queue     │
    │ Postgres│    │ (Cache)   │     │ (Jobs)    │
    └─────────┘    └───────────┘     └───────────┘

┌─────────────────────────────────────────────────────────────┐
│           المشرفون — لوحة التحكم (Vue.js SPA)                │
│     إدارة المستخدمين | المعاملات | الموافقات | التقارير      │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTPS / REST API (Admin)
                         ▼
                  Laravel Backend API
```

### 2.2 تقسيم المسؤوليات

#### تطبيق الموبايل — iOS + Android
- **المنصة:** Flutter (موصى به) أو React Native — قرار يُتخذ مع الفريق
- واجهة المستخدم: الرصيد، الإيداع، الإرسال، السجل، الملف الشخصي
- Push Notifications (Firebase Cloud Messaging)
- التحقق من صحة المدخلات على مستوى العميل
- دعم RTL للغة العربية
- Biometric Login (بصمة / Face ID) — اختياري
- Offline-aware UI (عرض آخر بيانات مع تنبيه عند انقطاع الاتصال)

#### لوحة التحكم — Vue.js 3
- **SPA** باستخدام Vue 3 + Vue Router + Pinia
- **للمشرفين فقط** — ليست واجهة المستخدم النهائي
- إدارة المستخدمين، المعاملات، طلبات الإيداع والسحب
- مراجعة KYC والموافقات
- تقارير وإحصائيات وإعدادات النظام
- دعم RTL للغة العربية
- Responsive Design (ديسكتوب أساساً، مع دعم تابلت)

#### Backend — Laravel 11
- **RESTful API** محمي بـ Laravel Sanctum (توكنات للموبايل + الجلسات للوحة الإدارة)
- إدارة المحافظ والأرصدة (SYP / USD)
- معالجة طلبات الإيداع والسحب والتحويل
- نظام موافقات إدارية للعمليات الحساسة
- Jobs و Queues لمعالجة الإشعارات والعمليات غير المتزامنة
- سجلات تدقيق (Audit Logs)
- Rate Limiting وصلاحيات متعددة المستويات

#### قاعدة البيانات
- **MySQL 8** أو **PostgreSQL 15**
- جداول: users, wallets, wallet_balances, transactions, deposit_requests, withdrawal_requests, transfers, admin_users, audit_logs, settings

#### Redis
- تخزين مؤقت للأرصدة
- Rate Limiting
- جلسات لوحة الإدارة

#### Queue System
- Laravel Horizon + Redis
- معالجة: إشعارات Push، إرسال البريد، معالجة طلبات الإيداع/السحب

---

## 3. كيف يعمل النظام؟ (Business Logic)

### 3.1 تسجيل المستخدم وإنشاء المحفظة

```
المستخدم يسجّل عبر التطبيق → Laravel ينشئ حساباً
                            → يُنشأ محفظة بعملتين: SYP + USD (رصيد صفر)
                            → يُعرض للمستخدم رصيده في التطبيق
```

### 3.2 الإيداع (Deposit Flow)

```
1. المستخدم يطلب إيداعاً من التطبيق (المبلغ + العملة + طريقة الإيداع)
2. يُنشأ طلب إيداع بحالة "قيد المراجعة"
3. المستخدم ينفّذ الإيداع خارجياً (تحويل بنكي، إيداع نقدي عند وكيل، …)
4. يرفع إثبات الإيداع (صورة إيصال) إن لزم
5. المشرف يراجع الطلب من لوحة Vue.js:
   - موافقة → تحديث الرصيد + إشعار المستخدم
   - رفض → إشعار مع السبب
```

**طرق الإيداع المحتملة (يُحدد مع العميل):**
- تحويل بنكي مع مراجعة يدوية
- إيداع عند وكيل/فرع معتمد
- تكامل مع بوابة دفع (مرحلة لاحقة)

### 3.3 التحويل الداخلي (P2P Transfer)

```
1. المستخدم يختار مستلماً (برقم الهاتف / معرّف المحفظة / QR)
2. يحدد المبلغ والعملة (SYP أو USD)
3. التحقق من:
   - كفاية الرصيد
   - حدود التحويل اليومية/الشهرية
   - KYC إن كان مطلوباً
   - PIN أو 2FA للتأكيد
4. خصم من المرسل + إضافة للمستلم (معاملة ذرية Atomic Transaction)
5. إشعار الطرفين
```

### 3.4 السحب (Withdrawal Flow)

```
1. المستخدم يطلب سحباً (المبلغ + العملة + طريقة السحب + بيانات الوجهة)
2. التحقق من الرصيد والحدود وKYC
3. إنشاء طلب سحب بحالة "قيد المراجعة"
4. المشرف يراجع من لوحة التحكم:
   - موافقة → تنفيذ السحب (تحويل بنكي / تسليم نقدي) → تحديث الحالة
   - رفض → إرجاع الرصيد المحجوز + إشعار
5. إشعار المستخدم عند الاكتمال
```

### 3.5 نموذج المحفظة (Wallet Model)

#### محفظة مركزية Ledger (موصى به)
- الأرصدة مخزّنة في قاعدة البيانات (دفتر محاسبي)
- كل عملية تُسجَّل كقيد في `transactions` مع رصيد قبل/بعد
- **ميزة:** تحكم كامل، سرعة، لا حاجة لبلوكشين
- **عيب:** ثقة كاملة في المنصة — يتطلب أماناً ومراجعة داخلية عالية

#### قواعد المحاسبة
- استخدام **Database Transactions** لضمان عدم فقدان أو تكرار الأموال
- **Pessimistic Locking** على صف الرصيد عند كل عملية
- تسجيل كل تغيير في `audit_logs`

---

## 4. التكاملات الخارجية

### 4.1 الخدمات المطلوبة

| الخدمة | الغرض | مزود مقترح |
|--------|-------|------------|
| Push Notifications | إشعارات التطبيق | Firebase Cloud Messaging |
| SMTP / Email API | إشعارات البريد | SendGrid, Mailgun |
| SMS Gateway | OTP و2FA | Twilio, Unifonic |
| Object Storage | مستندات KYC وإيصالات الإيداع | AWS S3, DigitalOcean Spaces |
| KYC Provider | التحقق من الهوية (مرحلة لاحقة) | Sumsub, Onfido |

### 4.2 بوابات الدفع والبنوك (مرحلة لاحقة)

| التكامل | الوصف | الأولوية |
|---------|-------|----------|
| تحويل بنكي يدوي | مراجعة إدارية لكل إيداع/سحب | المرحلة الأولى |
| بوابة دفع | أتمتة الإيداع الإلكتروني | لاحقاً |
| ربط بنكي API | تحقق تلقائي من التحويلات | لاحقاً |

---

## 5. الأمان (Security)

### 5.1 متطلبات أمنية إلزامية

| المتطلب | التفاصيل |
|---------|----------|
| HTTPS إلزامي | TLS 1.3 على كل الاتصالات |
| تشفير كلمات المرور | bcrypt / Argon2 |
| PIN للمعاملات | رمز سري للتحويل والسحب |
| 2FA | TOTP أو SMS للعمليات الحساسة |
| Rate Limiting | حد أقصى لمحاولات الدخول والتحويل |
| IP Whitelisting | للوحة الإدارة (اختياري) |
| Audit Logs | تسجيل كل عملية حساسة |
| CSRF Protection | Laravel built-in (لوحة الإدارة) |
| Input Validation | على الموبايل و Backend |
| Biometric Auth | بصمة / Face ID على الموبايل (اختياري) |
| Session/Token Management | انتهاء صلاحية التوكنات + إبطال عند تسجيل الخروج |

### 5.2 حماية الأموال

```
┌─────────────────────────────────────────────┐
│         حسابات بنكية / خزينة المنصة         │
│         (أموال المستخدمين الفعلية)          │
└──────────────────┬──────────────────────────┘
                   │ مطابقة يومية (Reconciliation)
┌──────────────────▼──────────────────────────┐
│         Ledger داخلي (قاعدة البيانات)        │
│         أرصدة المستخدمين SYP + USD           │
└─────────────────────────────────────────────┘
```

- **مطابقة يومية:** مقارنة إجمالي أرصدة المستخدمين مع الرصيد الفعلي في الحسابات البنكية
- **حدود سحب:** يومية وشهرية قابلة للتعديل من لوحة الإدارة
- **موافقة يدوية:** للسحوبات فوق حد معين

### 5.3 اختبارات الأمان المطلوبة

- Penetration Testing قبل الإطلاق
- مراجعة كود (Code Review) للأجزاء الحساسة
- اختبار سيناريوهات: Race Conditions, Double Spending, SQL Injection, IDOR

---

## 6. الموافقات والامتثال القانوني (Compliance)

### 6.1 الموافقات المحتملة

> **تنبيه:** المتطلبات تختلف حسب بلد التشغيل. يجب استشارة محامٍ متخصص في الخدمات المالية.

| الموافقة / المتطلب | الوصف | إلزامي؟ |
|-------------------|-------|---------|
| **ترخيص مؤسسة مالية / محفظة إلكترونية** | ترخيص من الجهة الرقابية المحلية | حسب الدولة |
| **تسجيل شركة** | كيان قانوني مسجّل | نعم |
| **KYC (اعرف عميلك)** | التحقق من هوية المستخدم | موصى به بشدة |
| **AML (مكافحة غسل الأموال)** | مراقبة المعاملات المشبوهة | موصى به بشدة |
| **سياسة الخصوصية** | وثيقة قانونية | نعم |
| **شروط الاستخدام** | Terms of Service | نعم |

### 6.2 KYC — مستويات مقترحة

| المستوى | المتطلبات | حدود |
|---------|-----------|------|
| **أساسي** | بريد + هاتف | استقبال فقط، تحويل محدود |
| **متوسط** | هوية + صورة شخصية | سحب حتى X / يوم |
| **كامل** | هوية + إثبات عنوان | بدون حدود |

---

## 7. هيكل قاعدة البيانات (مفاهيمي)

### 7.1 الجداول الرئيسية

```
users
├── id, name, email, phone, password_hash
├── kyc_status (pending/verified/rejected)
├── kyc_level (basic/medium/full)
├── pin_hash, two_factor_enabled, two_factor_secret
├── status (active/suspended/banned)
└── timestamps

wallets
├── id, user_id
├── wallet_number (معرّف فريد للتحويلات)
└── timestamps

wallet_balances
├── id, wallet_id
├── currency (SYP/USD)
├── balance, locked_balance (محجوز لطلبات معلّقة)
└── updated_at

transactions
├── id, user_id, wallet_id
├── type (deposit/withdrawal/transfer_in/transfer_out)
├── currency (SYP/USD)
├── amount, fee
├── balance_before, balance_after
├── reference_id (ربط بطلب إيداع/سحب/تحويل)
├── status (pending/completed/failed/cancelled)
├── description
└── timestamps

deposit_requests
├── id, user_id, amount, currency
├── method (bank_transfer/cash/agent)
├── proof_image_url
├── status (pending/approved/rejected)
├── reviewed_by (admin_id)
└── timestamps

withdrawal_requests
├── id, user_id, amount, currency
├── method, destination_details (JSON)
├── status (pending/approved/processing/completed/rejected)
├── approved_by (admin_id)
└── timestamps

transfers
├── id, sender_id, receiver_id
├── amount, currency, fee
├── status, note
└── timestamps

admin_users
├── id, name, email, role (super_admin/support/compliance)
└── permissions

audit_logs
├── id, user_id, action, ip_address, details
└── created_at

settings
├── key, value (حدود التحويل، الرسوم، إعدادات النظام)
```

---

## 8. واجهات API (مفاهيمية)

### 8.1 API المستخدم (لتطبيق الموبايل)

| Method | Endpoint | الوصف |
|--------|----------|-------|
| POST | `/api/auth/register` | تسجيل حساب جديد |
| POST | `/api/auth/login` | تسجيل الدخول |
| POST | `/api/auth/2fa/verify` | التحقق من 2FA |
| POST | `/api/auth/pin/set` | تعيين PIN للمعاملات |
| POST | `/api/auth/pin/verify` | التحقق من PIN |
| GET | `/api/wallet` | عرض المحفظة والأرصدة (SYP + USD) |
| POST | `/api/wallet/deposit` | طلب إيداع |
| POST | `/api/wallet/withdraw` | طلب سحب |
| POST | `/api/wallet/transfer` | تحويل لمستخدم آخر |
| GET | `/api/wallet/lookup/{identifier}` | البحث عن مستلم للتحويل |
| GET | `/api/transactions` | سجل المعاملات |
| GET | `/api/transactions/{id}` | تفاصيل معاملة |
| POST | `/api/kyc/submit` | رفع مستندات KYC |
| GET | `/api/profile` | الملف الشخصي |
| PUT | `/api/profile` | تحديث الملف الشخصي |
| POST | `/api/devices/register` | تسجيل جهاز لـ Push Notifications |

### 8.2 API الإدارة (للوحة Vue.js)

| Method | Endpoint | الوصف |
|--------|----------|-------|
| GET | `/api/admin/users` | قائمة المستخدمين |
| GET | `/api/admin/users/{id}` | تفاصيل مستخدم |
| PUT | `/api/admin/users/{id}/status` | تعليق/تفعيل مستخدم |
| GET | `/api/admin/deposits` | طلبات الإيداع |
| PUT | `/api/admin/deposits/{id}/review` | مراجعة إيداع |
| GET | `/api/admin/withdrawals` | طلبات السحب |
| PUT | `/api/admin/withdrawals/{id}/approve` | الموافقة على سحب |
| PUT | `/api/admin/withdrawals/{id}/reject` | رفض سحب |
| GET | `/api/admin/transactions` | كل المعاملات |
| GET | `/api/admin/dashboard` | إحصائيات |
| GET | `/api/admin/kyc` | طلبات KYC |
| PUT | `/api/admin/kyc/{id}/review` | مراجعة KYC |
| GET | `/api/admin/settings` | إعدادات النظام |
| PUT | `/api/admin/settings` | تحديث الإعدادات |
| GET | `/api/admin/reconciliation` | تقرير المطابقة |

---

## 9. هيكل المشروع (Project Structure)

### 9.1 Backend — Laravel

```
backend/
├── app/
│   ├── Http/Controllers/Api/
│   │   ├── AuthController.php
│   │   ├── WalletController.php
│   │   ├── TransactionController.php
│   │   ├── TransferController.php
│   │   └── Admin/
│   ├── Models/
│   │   ├── User.php
│   │   ├── Wallet.php
│   │   ├── WalletBalance.php
│   │   ├── Transaction.php
│   │   ├── DepositRequest.php
│   │   └── WithdrawalRequest.php
│   ├── Services/
│   │   ├── WalletService.php
│   │   ├── TransferService.php
│   │   ├── DepositService.php
│   │   ├── WithdrawalService.php
│   │   └── ReconciliationService.php
│   ├── Jobs/
│   │   ├── ProcessWithdrawal.php
│   │   ├── SendPushNotification.php
│   │   └── SendNotification.php
│   └── Events/
├── config/
├── database/migrations/
├── routes/api.php
└── tests/
```

### 9.2 تطبيق الموبايل

```
mobile/
├── lib/ (Flutter) أو src/ (React Native)
│   ├── screens/
│   │   ├── auth/
│   │   │   ├── login.dart
│   │   │   └── register.dart
│   │   ├── wallet/
│   │   │   ├── dashboard.dart
│   │   │   ├── deposit.dart
│   │   │   ├── withdraw.dart
│   │   │   ├── transfer.dart
│   │   │   └── transactions.dart
│   │   └── profile/
│   │       ├── profile.dart
│   │       └── kyc.dart
│   ├── services/ (API calls)
│   ├── models/
│   ├── widgets/
│   └── locales/ (عربي/إنجليزي)
├── android/
├── ios/
└── pubspec.yaml (أو package.json)
```

### 9.3 لوحة التحكم — Vue.js

```
admin-dashboard/
├── src/
│   ├── views/
│   │   ├── auth/
│   │   │   └── Login.vue
│   │   ├── Dashboard.vue
│   │   ├── Users.vue
│   │   ├── Deposits.vue
│   │   ├── Withdrawals.vue
│   │   ├── Transactions.vue
│   │   ├── KYC.vue
│   │   ├── Reconciliation.vue
│   │   └── Settings.vue
│   ├── components/
│   ├── stores/ (Pinia)
│   ├── services/ (API calls)
│   ├── router/
│   └── locales/ (i18n — عربي/إنجليزي)
├── public/
└── package.json
```

---

## 10. البنية التحتية (Infrastructure)

### 10.1 بيئات التشغيل

| البيئة | الغرض |
|--------|-------|
| **Development** | تطوير محلي |
| **Staging** | اختبار قبل الإنتاج |
| **Production** | الإنتاج |

### 10.2 متطلبات السيرفر (Production)

| المكون | المواصفات المقترحة |
|--------|-------------------|
| Application Server | 4 vCPU, 8GB RAM (Laravel) |
| Database Server | 2 vCPU, 4GB RAM (MySQL/Postgres) |
| Redis | 1 vCPU, 2GB RAM |
| Queue Worker | 2 vCPU, 4GB RAM |
| Object Storage | لتخزين مستندات KYC |
| SSL | Let's Encrypt أو CloudFlare |
| Backup | نسخ يومي لقاعدة البيانات |

### 10.3 نشر التطبيق

| المنصة | القناة |
|--------|--------|
| Android | Google Play Store |
| iOS | Apple App Store |
| لوحة الإدارة | استضافة ويب (Subdomain مثل admin.example.com) |

---

## 11. الاختبار (Testing Strategy)

### 11.1 أنواع الاختبارات

| النوع | الأداة | التغطية |
|-------|--------|---------|
| Unit Tests | PHPUnit (Laravel) | Services, Models |
| Feature Tests | PHPUnit | API Endpoints |
| Mobile Tests | Flutter Test / Jest | Screens, Widgets |
| Admin Tests | Vitest + Vue Test Utils | Components |
| E2E Tests | Detox / Maestro (موبايل), Cypress (إدارة) | User Flows |

### 11.2 سيناريوهات اختبار حرجة

1. تسجيل مستخدم → إنشاء محفظة → التحقق من رصيد صفر بعملتين
2. طلب إيداع → موافقة إدارية → تحديث الرصيد
3. تحويل بين مستخدمين → خصم وإضافة صحيحة
4. طلب سحب → موافقة → خصم الرصيد
5. محاولة تحويل برصيد غير كافٍ → رفض
6. محاولة عمليتين متزامنتين على نفس الرصيد → لا تكرار
7. تفعيل PIN → محاولة تحويل بدون PIN → رفض

---

## 12. المراقبة والتنبيهات (Monitoring)

| الأداة | الغرض |
|--------|-------|
| Laravel Telescope | تتبع الطلبات والأخطاء (Dev) |
| Sentry | تتبع الأخطاء (Production) |
| Laravel Horizon | مراقبة Queues |
| Uptime Robot | مراقبة توفر API ولوحة الإدارة |
| Custom Alerts | تنبيه عند: عدم مطابقة الأرصدة، سحب كبير، محاولة اختراق |

---

## 13. المخاطر التقنية والتخفيف منها

| الخطر | الاحتمال | التأثير | التخفيف |
|-------|---------|---------|---------|
| Race Condition على الأرصدة | متوسط | عالي | Database Locking + Transactions |
| اختراق حساب مستخدم | متوسط | عالي | 2FA + PIN + Rate Limiting |
| عدم مطابقة الأرصدة | متوسط | كارثي | Reconciliation يومي + تنبيهات |
| رفض متجر التطبيقات | منخفض | متوسط | الالتزام بسياسات Apple/Google |
| تغييرات تنظيمية | متوسط | عالي | استشارة قانونية مستمرة |

---

## 14. الحزم والمكتبات المقترحة

### Laravel (Backend)
| الحزمة | الغرض |
|--------|-------|
| `laravel/sanctum` | API Authentication |
| `pragmarx/google2fa-laravel` | 2FA |
| `spatie/laravel-permission` | صلاحيات الإدارة |
| `spatie/laravel-activitylog` | Audit Logs |
| `laravel/horizon` | Queue Management |
| `kreait/laravel-firebase` | Push Notifications |

### تطبيق الموبايل (Flutter)
| الحزمة | الغرض |
|--------|-------|
| `dio` | HTTP Client |
| `flutter_secure_storage` | تخزين التوكن بأمان |
| `firebase_messaging` | Push Notifications |
| `local_auth` | بصمة / Face ID |
| `flutter_localizations` | تعدد اللغات |

### Vue.js (لوحة التحكم)
| الحزمة | الغرض |
|--------|-------|
| `vue@3` | Framework |
| `vue-router@4` | Routing |
| `pinia` | State Management |
| `axios` | HTTP Client |
| `vue-i18n` | تعدد اللغات |
| `tailwindcss` | Styling |
| `headlessui/vue` | UI Components |
| `chart.js` + `vue-chartjs` | رسوم بيانية |

---

## 15. قرارات يجب اتخاذها قبل البدء

| # | القرار | الخيارات | التوصية |
|---|--------|----------|---------|
| 1 | منصة الموبايل | Flutter / React Native / Native | Flutter |
| 2 | طرق الإيداع/السحب | يدوي / بوابة دفع / وكلاء | يدوي أولاً |
| 3 | KYC | إلزامي / اختياري / حسب الحد | إلزامي للسحب |
| 4 | موافقة السحب | تلقائي / يدوي / هجين | هجين (تلقائي تحت حد معين) |
| 5 | رسوم التحويل | على المرسل / المستلم / مجاني | على المرسل |
| 6 | اللغات | عربي / إنجليزي / كلاهما | كلاهما |
| 7 | PIN + 2FA | إلزامي / اختياري | PIN إلزامي + 2FA للسحب |
| 8 | مزود KYC | يدوي / Sumsub / Onfido | يدوي أولاً |

---

## 16. ملخص

هذا المشروع **قابل للتنفيذ** باستخدام Laravel + تطبيق موبايل + Vue.js للإدارة، ويتطلب:
1. **خبرة في تطوير الموبايل** (Flutter أو React Native)
2. **اهتمام أمني عالي** (أموال حقيقية — عملات تقليدية)
3. **استشارة قانونية** قبل الإطلاق
4. **نظام محاسبي دقيق** مع مطابقة يومية للأرصدة
5. **بنية تحتية موثوقة** مع نسخ احتياطي ومراقبة

البدء بمحفظة SYP/USD مع إيداع وسحب يدوي وتحويل داخلي بين المستخدمين هو المسار الأقل تعقيداً والأسرع للإطلاق.

---

*هذه الوثيقة مرجع تقني لفريق التطوير. أي تعديل على النطاق أو القرارات المعمارية يجب توثيقه واعتماده من أصحاب المصلحة.*
