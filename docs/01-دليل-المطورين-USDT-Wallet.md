# دليل المطورين — محفظة USDT الرقمية
## Laravel (Backend) + Vue.js (Frontend)

**الإصدار:** 1.0  
**التاريخ:** يوليو 2026  
**الغرض:** وثيقة تقنية موجهة لفريق التطوير — لا تحتوي على كود، بل على الأفكار المعمارية، المتطلبات، التكاملات، والموافقات المطلوبة.

---

## 1. نظرة عامة على المشروع

### 1.1 ما هو المشروع؟
منصة محفظة رقمية **مخصصة لعملة USDT فقط**، تتيح للمستخدمين:
- **استقبال** USDT عبر عنوان محفظة مخصص
- **إرسال** USDT إلى عناوين خارجية
- **عرض** الرصيد وسجل المعاملات

**لا يوجد تداول أو تحويل بين عملات** — فقط إرسال واستقبال USDT.

### 1.2 نطاق المشروع (Scope)

| ضمن النطاق | خارج النطاق |
|------------|-------------|
| تسجيل ودخول المستخدمين | تداول USDT مقابل عملات أخرى |
| إنشاء محفظة USDT لكل مستخدم | شراء USDT ببطاقة ائتمان |
| استقبال USDT (Deposit) | P2P بين المستخدمين |
| إرسال USDT (Withdrawal) | Staking أو Farming |
| سجل المعاملات | دعم عملات أخرى غير USDT |
| لوحة تحكم إدارية | تطبيق موبايل (مرحلة لاحقة اختيارية) |
| إشعارات (بريد / داخل التطبيق) | |

### 1.3 الشبكات المدعومة (قرار معماري مبكر)

USDT متوفر على عدة شبكات بلوكشين. يجب تحديد الشبكات المدعومة **قبل بدء التطوير**:

| الشبكة | المعيار | رسوم التحويل | سرعة التأكيد | ملاحظات |
|--------|---------|--------------|--------------|---------|
| **TRC20** (Tron) | TRC-20 | منخفضة جداً (~1 USDT) | ~3 ثوانٍ | الأكثر شيوعاً للتحويلات |
| **ERC20** (Ethereum) | ERC-20 | مرتفعة (تتغير حسب Gas) | ~15 ثانية–5 دقائق | شائعة لكن مكلفة |
| **BEP20** (BSC) | BEP-20 | منخفضة | ~3 ثوانٍ | بديل أرخص عن Ethereum |

**التوصية للمرحلة الأولى:** البدء بشبكة **TRC20** فقط لتقليل التعقيد، ثم إضافة شبكات أخرى لاحقاً.

---

## 2. المعمارية التقنية (Architecture)

### 2.1 هيكل النظام العام

```
┌─────────────────────────────────────────────────────────────┐
│                    المستخدم النهائي                          │
│              (متصفح — Vue.js SPA)                           │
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
                         │
              ┌──────────▼──────────┐
              │ Blockchain Service   │
              │ (Tron / ETH / BSC)  │
              └──────────┬──────────┘
                         │
              ┌──────────▼──────────┐
              │ عقدة البلوكشين أو    │
              │ مزود API خارجي       │
              │ (TronGrid, Infura)  │
              └─────────────────────┘
```

### 2.2 تقسيم المسؤوليات

#### Frontend — Vue.js 3
- **SPA** (Single Page Application) باستخدام Vue 3 + Vue Router + Pinia
- واجهة المستخدم: استقبال، إرسال، الرصيد، السجل
- التحقق من صحة المدخلات على مستوى العميل
- عرض QR Code لعنوان الاستقبال
- دعم RTL للغة العربية
- Responsive Design (موبايل + ديسكتوب)

#### Backend — Laravel 11
- **RESTful API** محمي بـ JWT أو Laravel Sanctum
- إدارة المحافظ والمفاتيح الخاصة (مشفّرة)
- مراقبة البلوكشين للإيداعات الواردة
- معالجة طلبات السحب (Withdrawal)
- لوحة تحكم إدارية (يمكن أن تكون Vue.js منفصلة أو Inertia.js)
- Jobs و Queues لمعالجة المعاملات بشكل غير متزامن
- سجلات تدقيق (Audit Logs)

#### قاعدة البيانات
- **MySQL 8** أو **PostgreSQL 15**
- جداول: users, wallets, transactions, withdrawals, deposits, admin_users, audit_logs, settings

#### Redis
- تخزين مؤقت للأرصدة
- Rate Limiting
- جلسات المستخدمين

#### Queue System
- Laravel Horizon + Redis
- معالجة: مراقبة الإيداعات، تنفيذ السحوبات، إرسال الإشعارات

---

## 3. كيف يعمل النظام؟ (Business Logic)

### 3.1 تسجيل المستخدم وإنشاء المحفظة

```
المستخدم يسجّل → Laravel ينشئ حساباً
                → يُولَّد زوج مفاتيح (Public/Private Key) للشبكة المختارة
                → المفتاح الخاص يُشفَّر ويُخزَّن في قاعدة البيانات
                → يُعرض عنوان المحفظة (Public Address) للمستخدم
```

**نقطة حرجة:** المفتاح الخاص يجب أن يُشفَّر باستخدام **AES-256** مع مفتاح رئيسي (Master Key) مخزّن في متغيرات البيئة أو **HSM/KMS** في الإنتاج.

### 3.2 استقبال USDT (Deposit Flow)

```
1. المستخدم يعرض عنوان محفظته (أو QR Code)
2. مرسل خارجي يرسل USDT إلى هذا العنوان على البلوكشين
3. خدمة المراقبة (Watcher Service) تفحص البلوكشين دورياً:
   - عبر TronGrid API (لـ TRC20)
   - أو عقدة Tron كاملة (Full Node)
4. عند اكتشاف تحويل وارد:
   - التحقق من عدد التأكيدات (Confirmations) — عادة 19+ لـ Tron
   - تسجيل الإيداع في قاعدة البيانات
   - تحديث رصيد المستخدم
   - إرسال إشعار للمستخدم
```

### 3.3 إرسال USDT (Withdrawal Flow)

```
1. المستخدم يدخل: عنوان المستلم + المبلغ + الشبكة
2. التحقق من:
   - صحة العنوان (Address Validation)
   - كفاية الرصيد (بما في ذلك رسوم الشبكة)
   - حدود السحب اليومية/الشهرية
   - 2FA إن كان مفعّلاً
3. إنشاء طلب سحب بحالة "قيد المراجعة" أو "قيد التنفيذ"
4. Job في Queue يقوم بـ:
   - بناء معاملة البلوكشين
   - توقيعها بالمفتاح الخاص
   - بثها (Broadcast) للشبكة
5. مراقبة تأكيد المعاملة
6. تحديث الحالة + إشعار المستخدم
```

### 3.4 نموذج المحفظة (Wallet Model)

يوجد نموذجان شائعان — يجب اختيار أحدهما مع العميل:

#### النموذج أ: محفظة مخصصة لكل مستخدم (Recommended)
- كل مستخدم له عنوان بلوكشين فريد
- المفاتيح الخاصة مخزّنة مشفّرة على السيرفر
- **ميزة:** تتبع دقيق لكل إيداع
- **عيب:** إدارة أمنية أعلى للمفاتيح

#### النموذج ب: محفظة مركزية (Hot Wallet) + عناوين فرعية
- محفظة رئيسية واحدة (Hot Wallet) للمنصة
- عناوين فرعية (Sub-addresses) أو Memo/Tag لتمييز المستخدمين
- **ميزة:** إدارة أسهل للسحوبات
- **عيب:** TRC20 لا يدعم Memo بشكل أصلي — يحتاج حلول بديلة

**التوصية:** النموذج أ للمرحلة الأولى مع TRC20.

---

## 4. التكامل مع البلوكشين

### 4.1 خيارات التكامل

| الخيار | الوصف | التكلفة | التعقيد |
|--------|-------|---------|---------|
| **API مزود خارجي** | TronGrid, Infura, Alchemy, QuickNode | اشتراك شهري | منخفض |
| **عقدة كاملة (Full Node)** | تشغيل عقدة Tron/Eth محلياً | تكلفة سيرفر عالية | مرتفع |
| **مكتبات PHP** | iexbase/tron-api, web3.php | مجاني + تكلفة API | متوسط |

**التوصية:** البدء بـ **TronGrid API** (مجاني بحدود) + مكتبة `iexbase/tron-api` لـ Laravel.

### 4.2 الخدمات الخارجية المطلوبة

| الخدمة | الغرض | مزود مقترح |
|--------|-------|------------|
| TronGrid API | قراءة البلوكشين + بث المعاملات | trongrid.io |
| Tron Energy/Bandwidth | تغطية رسوم الشبكة | شراء TRX أو استئجار Energy |
| SMTP / Email API | إشعارات البريد | SendGrid, Mailgun |
| SMS Gateway | 2FA عبر SMS | Twilio, Unifonic |
| Cloud KMS | تشفير المفاتيح | AWS KMS, HashiCorp Vault |

### 4.3 رسوم الشبكة (Gas/Energy)

- تحويلات TRC20 تحتاج **Energy** أو **TRX** كرسوم
- المنصة تحتاج محفظة **TRX** لدفع رسوم السحوبات نيابة عن المستخدمين
- يجب تحديد سياسة: هل الرسوم على المستخدم أم المنصة؟

---

## 5. الأمان (Security)

### 5.1 متطلبات أمنية إلزامية

| المتطلب | التفاصيل |
|---------|----------|
| تشفير المفاتيح الخاصة | AES-256-GCM + Master Key في KMS |
| HTTPS إلزامي | TLS 1.3 على كل الاتصالات |
| 2FA | TOTP (Google Authenticator) أو SMS |
| Rate Limiting | حد أقصى لمحاولات الدخول والسحب |
| IP Whitelisting | للوحة الإدارة |
| Audit Logs | تسجيل كل عملية حساسة |
| CSRF Protection | Laravel built-in |
| Input Validation | على Frontend و Backend |
| Withdrawal Confirmation | تأكيد عبر البريد أو 2FA قبل التنفيذ |
| Cold Wallet | تخزين الأموال الزائدة في محفظة باردة |

### 5.2 Hot Wallet vs Cold Wallet

```
┌─────────────────────────────────────────────┐
│              Cold Wallet (95%)               │
│         أموال المستخدمين المخزّنة           │
│         مفتاح خاص offline / HSM             │
└──────────────────┬──────────────────────────┘
                   │ تحويل دوري
┌──────────────────▼──────────────────────────┐
│              Hot Wallet (5%)               │
│         للسحوبات اليومية الفورية            │
│         مفتاح على السيرفر (مشفّر)           │
└─────────────────────────────────────────────┘
```

### 5.3 اختبارات الأمان المطلوبة

- Penetration Testing قبل الإطلاق
- مراجعة كود (Code Review) للأجزاء الحساسة
- اختبار سيناريوهات: Double Spending, Replay Attacks, SQL Injection

---

## 6. الموافقات والامتثال القانوني (Compliance)

### 6.1 الموافقات المحتملة حسب الدولة

> **تنبيه:** المتطلبات تختلف حسب بلد التشغيل وبلد المستخدمين. يجب استشارة محامٍ متخصص في العملات الرقمية.

| الموافقة / المتطلب | الوصف | إلزامي؟ |
|-------------------|-------|---------|
| **ترخيص مزود خدمات أصول افتراضية (VASP)** | ترخيص من الجهة الرقابية المحلية | حسب الدولة |
| **تسجيل شركة** | كيان قانوني مسجّل | نعم |
| **KYC (اعرف عميلك)** | التحقق من هوية المستخدم | موصى به بشدة |
| **AML (مكافحة غسل الأموال)** | مراقبة المعاملات المشبوهة | موصى به بشدة |
| **GDPR / حماية البيانات** | إذا كان هناك مستخدمون أوروبيون | حسب النطاق |
| **سياسة الخصوصية** | وثيقة قانونية | نعم |
| **شروط الاستخدام** | Terms of Service | نعم |
| **إفصاح المخاطر** | تحذير المستخدمين من مخاطر العملات الرقمية | نعم |

### 6.2 KYC — مستويات مقترحة

| المستوى | المتطلبات | حدود |
|---------|-----------|------|
| **أساسي** | بريد + هاتف | استقبال فقط، سحب محدود |
| **متوسط** | هوية + صورة شخصية | سحب حتى X USDT/يوم |
| **كامل** | هوية + إثبات عنوان + مصدر الأموال | بدون حدود |

### 6.3 أدوات KYC/AML المقترحة

- **Sumsub**, **Onfido**, **Jumio** — للتحقق من الهوية
- **Chainalysis**, **Elliptic** — لتحليل معاملات البلوكشين
- يمكن البدء بـ KYC يدوي من لوحة الإدارة ثم أتمتة لاحقاً

---

## 7. هيكل قاعدة البيانات (مفاهيمي)

### 7.1 الجداول الرئيسية

```
users
├── id, name, email, phone, password_hash
├── kyc_status (pending/verified/rejected)
├── kyc_level (basic/medium/full)
├── two_factor_enabled, two_factor_secret
├── status (active/suspended/banned)
└── timestamps

wallets
├── id, user_id, network (trc20/erc20/bep20)
├── address (عنوان البلوكشين)
├── encrypted_private_key
├── balance (USDT)
├── created_at

transactions
├── id, user_id, wallet_id
├── type (deposit/withdrawal)
├── amount, fee, network
├── tx_hash (هاش المعاملة على البلوكشين)
├── from_address, to_address
├── status (pending/confirming/completed/failed)
├── confirmations
└── timestamps

withdrawal_requests
├── id, user_id, amount, to_address, network
├── status (pending/approved/processing/completed/rejected)
├── approved_by (admin_id)
├── tx_hash
└── timestamps

admin_users
├── id, name, email, role (super_admin/support/compliance)
└── permissions

audit_logs
├── id, user_id, action, ip_address, details
└── created_at

settings
├── key, value (حدود السحب، رسوم، إعدادات الشبكة)
```

---

## 8. واجهات API (مفاهيمية)

### 8.1 API المستخدم

| Method | Endpoint | الوصف |
|--------|----------|-------|
| POST | `/api/auth/register` | تسجيل حساب جديد |
| POST | `/api/auth/login` | تسجيل الدخول |
| POST | `/api/auth/2fa/verify` | التحقق من 2FA |
| GET | `/api/wallet` | عرض المحفظة والرصيد |
| GET | `/api/wallet/address` | عنوان الاستقبال + QR |
| POST | `/api/wallet/withdraw` | طلب سحب USDT |
| GET | `/api/transactions` | سجل المعاملات |
| GET | `/api/transactions/{id}` | تفاصيل معاملة |
| POST | `/api/kyc/submit` | رفع مستندات KYC |
| GET | `/api/profile` | الملف الشخصي |
| PUT | `/api/profile` | تحديث الملف الشخصي |

### 8.2 API الإدارة

| Method | Endpoint | الوصف |
|--------|----------|-------|
| GET | `/api/admin/users` | قائمة المستخدمين |
| GET | `/api/admin/users/{id}` | تفاصيل مستخدم |
| PUT | `/api/admin/users/{id}/status` | تعليق/تفعيل مستخدم |
| GET | `/api/admin/withdrawals` | طلبات السحب |
| PUT | `/api/admin/withdrawals/{id}/approve` | الموافقة على سحب |
| PUT | `/api/admin/withdrawals/{id}/reject` | رفض سحب |
| GET | `/api/admin/transactions` | كل المعاملات |
| GET | `/api/admin/dashboard` | إحصائيات |
| GET | `/api/admin/kyc` | طلبات KYC |
| PUT | `/api/admin/kyc/{id}/review` | مراجعة KYC |
| GET | `/api/admin/settings` | إعدادات النظام |
| PUT | `/api/admin/settings` | تحديث الإعدادات |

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
│   │   └── Admin/
│   ├── Models/
│   │   ├── User.php
│   │   ├── Wallet.php
│   │   ├── Transaction.php
│   │   └── WithdrawalRequest.php
│   ├── Services/
│   │   ├── Blockchain/
│   │   │   ├── TronService.php
│   │   │   └── ContractInterface.php
│   │   ├── WalletService.php
│   │   ├── WithdrawalService.php
│   │   └── DepositWatcherService.php
│   ├── Jobs/
│   │   ├── ProcessWithdrawal.php
│   │   ├── WatchDeposits.php
│   │   └── SendNotification.php
│   └── Events/
├── config/
├── database/migrations/
├── routes/api.php
└── tests/
```

### 9.2 Frontend — Vue.js

```
frontend/
├── src/
│   ├── views/
│   │   ├── auth/
│   │   │   ├── Login.vue
│   │   │   └── Register.vue
│   │   ├── wallet/
│   │   │   ├── Dashboard.vue
│   │   │   ├── Receive.vue
│   │   │   ├── Send.vue
│   │   │   └── Transactions.vue
│   │   ├── profile/
│   │   │   ├── Profile.vue
│   │   │   └── KYC.vue
│   │   └── admin/
│   │       ├── Dashboard.vue
│   │       ├── Users.vue
│   │       ├── Withdrawals.vue
│   │       └── Settings.vue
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
| **Development** | تطوير محلي (Tron Shasta Testnet) |
| **Staging** | اختبار قبل الإنتاج (Testnet) |
| **Production** | الإنتاج (Mainnet) |

### 10.2 متطلبات السيرفر (Production)

| المكون | المواصفات المقترحة |
|--------|-------------------|
| Application Server | 4 vCPU, 8GB RAM (Laravel) |
| Database Server | 2 vCPU, 4GB RAM (MySQL/Postgres) |
| Redis | 1 vCPU, 2GB RAM |
| Queue Worker | 2 vCPU, 4GB RAM |
| CDN | CloudFlare للملفات الثابتة |
| SSL | Let's Encrypt أو CloudFlare |
| Backup | نسخ يومي لقاعدة البيانات |

### 10.3 مزودي سحابة مقترحون

- AWS, DigitalOcean, Hetzner, Linode
- **تنبيه:** بعض مزودي السحابة يقيّدون تطبيقات العملات الرقمية — تحقق من السياسات.

---

## 11. الاختبار (Testing Strategy)

### 11.1 أنواع الاختبارات

| النوع | الأداة | التغطية |
|-------|--------|---------|
| Unit Tests | PHPUnit (Laravel) | Services, Models |
| Feature Tests | PHPUnit | API Endpoints |
| Frontend Tests | Vitest + Vue Test Utils | Components |
| E2E Tests | Cypress / Playwright | User Flows |
| Blockchain Tests | Tron Shasta Testnet | إيداع وسحب حقيقي على Testnet |

### 11.2 سيناريوهات اختبار حرجة

1. تسجيل مستخدم → إنشاء محفظة → التحقق من العنوان
2. إيداع USDT على Testnet → اكتشاف تلقائي → تحديث الرصيد
3. طلب سحب → موافقة → تنفيذ على البلوكشين → تأكيد
4. محاولة سحب برصيد غير كافٍ → رفض
5. محاولة سحب لعنوان غير صالح → رفض
6. تفعيل 2FA → محاولة سحب بدون 2FA → رفض

---

## 12. المراقبة والتنبيهات (Monitoring)

| الأداة | الغرض |
|--------|-------|
| Laravel Telescope | تتبع الطلبات والأخطاء (Dev) |
| Sentry | تتبع الأخطاء (Production) |
| Laravel Horizon | مراقبة Queues |
| Uptime Robot | مراقبة توفر الموقع |
| Custom Alerts | تنبيه عند: رصيد Hot Wallet منخفض، فشل معاملة، محاولة اختراق |

---

## 13. المخاطر التقنية والتخفيف منها

| الخطر | الاحتمال | التأثير | التخفيف |
|-------|---------|---------|---------|
| اختراق المفاتيح الخاصة | متوسط | كارثي | KMS + Cold Wallet + 2FA |
| فشل عقدة البلوكشين | متوسط | عالي | مزود API احتياطي |
| Double Spending | منخفض | عالي | انتظار Confirmations كافية |
| تأخر في اكتشاف الإيداعات | متوسط | متوسط | Watcher متعدد + Webhook |
| رسوم Gas مرتفعة (ERC20) | عالي | متوسط | البدء بـ TRC20 فقط |
| تغييرات تنظيمية | متوسط | عالي | استشارة قانونية مستمرة |

---

## 14. الحزم والمكتبات المقترحة

### Laravel (Backend)
| الحزمة | الغرض |
|--------|-------|
| `laravel/sanctum` | API Authentication |
| `iexbase/tron-api` | تكامل Tron Blockchain |
| `pragmarx/google2fa-laravel` | 2FA |
| `spatie/laravel-permission` | صلاحيات الإدارة |
| `spatie/laravel-activitylog` | Audit Logs |
| `laravel/horizon` | Queue Management |
| `bacon/bacon-qr-code` | توليد QR Codes |

### Vue.js (Frontend)
| الحزمة | الغرض |
|--------|-------|
| `vue@3` | Framework |
| `vue-router@4` | Routing |
| `pinia` | State Management |
| `axios` | HTTP Client |
| `vue-i18n` | تعدد اللغات |
| `tailwindcss` | Styling |
| `headlessui/vue` | UI Components |
| `qrcode.vue` | QR Code Display |
| `chart.js` + `vue-chartjs` | رسوم بيانية (لوحة الإدارة) |

---

## 15. قرارات يجب اتخاذها قبل البدء

| # | القرار | الخيارات | التوصية |
|---|--------|----------|---------|
| 1 | الشبكة المدعومة | TRC20 / ERC20 / BEP20 / الكل | TRC20 أولاً |
| 2 | نموذج المحفظة | مخصصة / مركزية | مخصصة لكل مستخدم |
| 3 | KYC | إلزامي / اختياري / حسب الحد | إلزامي للسحب |
| 4 | موافقة السحب | تلقائي / يدوي / هجين | هجين (تلقائي تحت حد معين) |
| 5 | من يدفع رسوم الشبكة | المستخدم / المنصة | المستخدم |
| 6 | اللغات | عربي / إنجليزي / كلاهما | كلاهما |
| 7 | 2FA | إلزامي / اختياري | إلزامي للسحب |
| 8 | مزود KYC | يدوي / Sumsub / Onfido | يدوي أولاً |

---

## 16. ملخص

هذا المشروع **قابل للتنفيذ** باستخدام Laravel + Vue.js، لكنه يتطلب:
1. **خبرة في البلوكشين** (ليس تطوير ويب تقليدي فقط)
2. **اهتمام أمني عالي** (أموال حقيقية)
3. **استشارة قانونية** قبل الإطلاق
4. **اختبار مكثف** على Testnet قبل Mainnet
5. **بنية تحتية موثوقة** مع نسخ احتياطي ومراقبة

البدء بشبكة TRC20 واحدة ونموذج محفظة مخصصة هو المسار الأقل تعقيداً والأسرع للإطلاق.

---

*هذه الوثيقة مرجع تقني لفريق التطوير. أي تعديل على النطاق أو القرارات المعمارية يجب توثيقه واعتماده من أصحاب المصلحة.*
