# نمایهٔ مستندات پروژهٔ آواتار الامر

## مسیرهای جاری — ۱ دسامبر ۲۰۲۶

- ترتیب مطالعه و متن شروع کار برای ایجنت. [نقطهٔ شروع](NEXT_AGENT_START_HERE.md)
- تحویل شاخهٔ `avatar-v2`، وضعیت شخصیت‌ها، شواهد و مسیر ادامه. [تحویل پروژه](PROJECT_HANDOFF.md)
- آوا، شخصیت زن پروژه، با حرکت تأییدشده و رنگ مستقل مانتو، مقنعه و کفش. [فایل GLB](avatar-female/ava/ava.glb) · [راهنمای استفاده و ساخت](avatar-female/ava/README_FA.md)
- جوان بنفش، Plugin 0.1.4، نتیجهٔ گزارش مالک و بازخوانی کاتالوگ، ساخت ویندوز و قرارداد میزبان. [آخرین نسخه](LATEST_AVATAR_FA.md) · [گزارش انتشار](AVATAR_RELEASE_0_1_4_FA.md)
- اجرای آزمایشگاه و پوشهٔ هر شخصیت. [اجرا](RUN_AVATAR_LAB_FA.md) · [سبزپوش](avatar-olive-man/README_FA.md) · [آبی‌پوش](avatar-blue-man/README_FA.md) · [عینکی](avatar-elder-man/README_FA.md)
- انتخاب رنگ و پیش‌نمایش تمام‌قد در حالت A. [کنترل رنگ](avatar-lab/src/AvatarColorPanel.tsx) · [مواد و محدودهٔ رنگ](avatar-lab/src/avatar-color-materials.mjs) · [چرخش پیش‌نمایش](avatar-lab/src/AvatarTurntable.tsx)
- کپی کاری هم‌نشین ۲، انتخاب چهار شخصیت، وضوح تطبیقی و پوشیدگی گردن. [تحویل میزبان](../CodexBase/MeetingRoom2_AlAmr/MettingRoom_Published/PROJECT_HANDOFF.md) · [گزارش گردن](AVATAR_NECK_OCCLUSION_IN_ROOM_FA.md)
- ساخت شخصیت تازه، هندسهٔ مستقل چهره و بدن، پوشش از رفرنس و آزمون‌های پذیرش. [اسکیل 1.4.0 و متن تحویل](AVATAR_BUILDER_SKILL_HANDOFF_FA.md) · [ارزیابی اسکیل](AVATAR_SKILL_EVALUATION_FA.md)

## مراجع تاریخ‌دار

[ارزیابی نسخه‌های ۱.۳ و ۱.۴ اسکیل Avatar Builder — ۱۶ نوامبر ۲۰۲۶](AVATAR_SKILL_EVALUATION_FA.md): گزارش NVIDIA، شمارش کانتکست، آزمون تصمیم ساخت و محدودیت شواهد.

**بدن و پوشش مبتنی بر رفرنس، ۱۵ نوامبر ۲۰۲۶:** مرجع جاری ساخت شخصیت تازه [اسکیل 1.4.0](AVATAR_BUILDER_SKILL_HANDOFF_FA.md) است؛ قواعد چهرهٔ مستقل 1.3.0 حفظ شده‌اند. حجم و تناسب ناحیه‌ای بدن، لاغری/چاقی و فرم اصلی لباس باید از رفرنس در هندسه ساخته شوند؛ تغییر رنگ مدل ثابت کافی نیست. جزئیات کوچک یقه/برگردان، دکمه، دوخت و تزئینات صرفاً در تکسچر نمایش داده شوند و هندسهٔ جدا نداشته باشند. دهانهٔ اصلی گردن و حجم‌های اصلی پوشش حفظ شوند. ریگ، وزن‌ها، حرکت، تماس و نشستن برای تناسب‌های تازه تنظیم می‌شوند. این تحویل فقط اسکیل/مستندات است؛ آواتارهای موجود و محیط اجرا تغییر نکرده‌اند.

**اصلاح مسیر ساخت چهره، ۱۵ نوامبر ۲۰۲۶:** مالک پس از مقایسهٔ چهار آواتار، شباهت ساختاری صورت‌ها را ایراد دانست و خواست شخصیت‌های تازه از هندسهٔ مستقل مبتنی بر رفرنس ساخته شوند. مرجع جاری [اسکیل 1.3.0](AVATAR_BUILDER_SKILL_HANDOFF_FA.md) است. برای هویت تازه، سر آماده، قالب پارامتریک چهره، UV و morphهای صورت قبلی مبنای ساخت نیستند؛ ابتدا آناتومی سر از صفر، سپس توپولوژی و ریگ احساسات/گفتار مخصوص همان چهره ساخته می‌شود. منطق رفتار و حرکت قابل استفادهٔ مجدد است. دستورهای قدیمی حفظ چهره/UV فقط در دامنهٔ اصلاح همان شخصیت یا ادغام مدل نهاییِ ارائه‌شده توسط کاربر کاربرد دارند. این مرحله فقط اسکیل و مستندات را تغییر می‌دهد؛ بازسازی آواتارهای موجود یا اجرای محیط انجام نشده است.

**دستور تحویل و Git، ۵ نوامبر:** مالک نسخهٔ نهایی پذیرفته‌شده را مرجع اصلی و آمادهٔ دکمهٔ ارسال 0.1.3 خواست و ثبت/ارسال Git را مجاز کرد. [LATEST_AVATAR_FA.md](LATEST_AVATAR_FA.md) و [LATEST_AVATAR.json](LATEST_AVATAR.json) مرجع فعال مسیرها هستند: پوشهٔ اصلی `آواتار`، رابط `AvatarHybrid`، کپی مستقل `releases/avatar-hybrid-0.1.3/آواتار`. [گزارش تحویل](AVATAR_RELEASE_0_1_3_FA.md) وضعیت واقعی Git/بررسی‌ها را ثبت می‌کند. این دستور منع Git/آماده‌سازی پایین را برای همین نسخه رفع می‌کند؛ ارسال Registry با دکمهٔ خود مالک است.

**مرجع فعال پذیرفته‌شده — ۵ نوامبر:** [اصلاح نرم یقه با حفظ گردن](AVATAR_GARMENT_NECKLINE_FA.md)، [رسید و شواهد](docs/runs/avatar-neckline-soft-fit-2026-11-05/status.json). مالک تلاش دوباره را مجاز کرد و نتیجه را پسندید. ۷۵/۱۳ آزمون؛ فقط محلی، بدون Git/انتشار. راهنمای بازگشت قبلی صرفاً مبنا و بازیابی است.

[بازگشت لباس و توقف اصلاح یقه — ۵ نوامبر](AVATAR_CLOTH_RESTORE_FA.md): دستور نهایی مالک، بازگشت کامل لباس و حذف آزمایش‌ها، تطبیق هندسه/UV/وزن‌ها و متریال، ۷۴/۱۳ آزمون و مرز ادامه. **مرجع فعال؛ تغییر یقه متوقف است.**

[گردن صاف‌تر و یقهٔ نزدیک‌تر — ۵ نوامبر](AVATAR_NECK_COLLAR_FIT_FA.md): پرداخت زیر گوش‌ها، ترمیم موضعی یقه با همان هندسه/اطلس، وزن‌دهی و هزینهٔ سبک، آزمون حالات حرکت و مرز شواهد. **آخرین مرحله، آمادهٔ بازبینی مالک**.

[گردن کوتاه‌تر و ایستادن آرام — ۵ نوامبر](AVATAR_NECK_AND_IDLE_FA.md): اتصال یقه، حفظ ماسک گردن، جای‌گذاری سر، idle کم‌دامنه، آزمون و اندازه‌گیری. **آخرین مرحله، آمادهٔ بازبینی مالک**.

[تماس دست و چهرهٔ خوش‌رو — ۳ نوامبر](AVATAR_HAND_CONTACT_AND_EXPRESSION_FA.md): اصلاح دست در حرکت، سه حالت متمایز چهره، تصاویر و اندازه‌گیری نفوذ روی مش واقعی. **آخرین مرحله، آمادهٔ بازبینی مالک**.

[پرداخت سبک لباس و شلوار — ۳ نوامبر](AVATAR_CLOTH_LIGHTWEIGHT_FA.md): متریال مات‌تر، ریزنقشهٔ ۱۲۸×۱۲۸، حفظ دارایی‌های اصلی و چهره/دست، افزایش ۲۳۴۳ بایتی بسته، هزینهٔ واقعی قبل/بعد و مرز اعتبارسنجی. **آخرین مرحله، آمادهٔ بازبینی مالک**.

[آواتار واحد، دست‌های پذیرفته‌شده و پایش منابع — ۳ نوامبر](AVATAR_HANDS_AND_PERFORMANCE_FA.md): چهرهٔ ارتقایافته در مدل اصلی، ریگ هر پنج انگشت، پوست یکدست، اندازه و زاویهٔ مطابق مرجع، پذیرش مالک، راه‌انداز، هزینهٔ فایل/حافظه/CPU/GPU و حدود شواهد. **مرجع فعال نسخهٔ فعلی**.

[روش مرجع ساخت و ارتقای آواتار — پذیرفته‌شده در ۳ نوامبر ۲۰۲۶](AVATAR_CREATION_METHOD_FA.md): مدل دارای ریگ/احساسات، ویرایش بافت با حفظ UV، متریال پوست/چشم، prompt و کد قابل استفاده، ساخت و مقایسه، پذیرش مالک و وضعیت جداگانهٔ راه‌انداز الامر. **مبنای کارهای بعدی**؛ [رسید پذیرش و مستندسازی](docs/handoffs/2026-11-03-avatar-creation-method.json).

[سابقهٔ ارزیابی اولیهٔ ChatAvatar — ۳ نوامبر ۲۰۲۶](docs/reviews/2026-11-03-chatavatar/REVIEW_FA.md): مطالعهٔ اولیه پیش از ساخت نمونه؛ برای وضعیت جاری از راهنمای روش پذیرفته‌شدهٔ بالا استفاده شود.

[بازکردن یک‌کلیکی و مجوز میکروفن داخل الامر — ۲۷ اکتبر](RUN_AVATAR_LAB_FA.md): میان‌بر دسکتاپ، ساخت آخرین کد محلی، پنل «اجازه بده» خودِ الامر، رسید ساخت و خطاها؛ [شواهد اصلاح](docs/runs/avatar-launcher-mic-permission-2026-10-27/status.json).

[نسخهٔ لوکال میکروفن 0.1.3 — ۲۷ اکتبر](AVATAR_MICROPHONE_0_1_3_FA.md): گفتار و خندهٔ شنیداری، مدل compact، حفظ صورت/بدن، راه‌اندازها، ۵۹/۱۲ آزمون، Chrome با ورودی مصنوعی و پیش‌نمایش آمادهٔ الامر؛ منتظر بازبینی مالک با میکروفن واقعی.

[بررسی چهرهٔ تعاملی با gsplat-talkinghead — ۲۷ اکتبر](docs/reviews/2026-10-27-gsplat-talkinghead/REVIEW_FA.md): موتور صوت به ARKit، سازگاری ۵۱ کانال صورت/۱۵ viseme موجود، محدودیت API و تأخیر، تفاوت mesh/Gaussian، مجوز و نمونهٔ مستقل پیشنهادی. بررسی سورس؛ بدون پیاده‌سازی یا رندر تازه.

**ورود ایجنت بعدی — ۲۵ اکتبر ۲۰۲۶:** ابتدا [راهنمای شروع](NEXT_AGENT_START_HERE.md) و ابتدای [تحویل پروژه](PROJECT_HANDOFF.md) را بخوانید. نسخه‌های مستقل آواتار 0.1.2 و اسکیل 1.1.0، تاریخ شواهد، وضعیت ثبت‌نشدهٔ فایل‌ها و مرز ادامه در آن‌ها مشخص‌اند. [رسید وضعیت محلی](docs/handoffs/2026-10-25-documentation-status.json) بازخوانی بسته و وضعیت Git را ثبت می‌کند؛ آزمون/رندر تازه اجرا نشده است.

[اسکیل عمومی ساخت آواتار — ۲۲ اکتبر](AVATAR_BUILDER_SKILL_HANDOFF_FA.md): نسخهٔ مستقل 1.1.0، ظاهر و لباس دلخواه، میزبان مستقل، اصلاحات تماس کفش/دست/گردن، بستهٔ قابل انتقال و نتیجهٔ ۷۲ آزمون ابزار/ریاضیات؛ بدون رندر شخصیت تازه یا انتشار.

[اجرای یک‌کلیکی و فیلم‌برداری](RUN_AVATAR_LAB_FA.md): راه‌انداز Open-Avatar-Lab.cmd، ساخت هر بار از کد محلی، کنترل‌ها و گزارش خطا؛ دریافت از Registry یا Git و انتشار خودکار ندارد.

**مرجع جاری ۲۰۲۶/۱۰/۲۰:** [آماده‌سازی hybrid 0.1.2](AVATAR_HYBRID_RELEASE_PREPARATION_FA.md)، [راهنمای بستهٔ انتقال](docs/releases/hybrid-0.1.2/DELIVERY_FA.md) و شواهد `docs/releases/hybrid-0.1.2/preparation`. مالک آماده‌سازی الامر و ثبت Git را مجاز کرده؛ بندهای منع آماده‌سازی در سوابق پایین مربوط به مرحلهٔ پیشین‌اند. پذیرش دیداری کافی است و تکرار نمی‌شود.

## سابقهٔ مرحلهٔ محلی، پیش از دستور ۲۰ اکتبر

**وضعیت نهایی مرحلهٔ فعلی:** مالک خروجی مرحلهٔ دوم را پذیرفت و آن را کافی دانست؛ تست و تغییر بیشتر متوقف‌اند. محیط محلی پذیرفته‌شده حفظ شود. [گزارش مرحلهٔ دوم](AVATAR_HYBRID_PHASE2_FA.md) مرجع معتبر ادامه با دستور تازهٔ مالک است؛ Git/انتشار انجام نشود.

تاریخ به‌روزرسانی: ۲۰۲۶/۱۰/۱۹، زمان تهران. نمونهٔ مستقل مرحلهٔ دوم، با چهرهٔ تازه طبق مجوز مالک، لباس/حرکت V1 و احساسات/پرش V2 پذیرفته شده است. ۱۵ آزمون، ساخت و اجرای واقعی محلی موفق‌اند؛ گردن در نشستن/دویدن اصلاح شده است. مرجع جاری [گزارش مرحلهٔ دوم](AVATAR_HYBRID_PHASE2_FA.md) و PROJECT_HANDOFF.md است؛ تست بیشتر، Git و آماده‌سازی انتشار انجام نمی‌شوند.

## ترتیب ورود ایجنت نسخهٔ دوم

| سند ریشه | کاربرد |
| ---: | ---: |
| راهنمای [ایجنت پروژه](AGENTS.md) | قواعد حفظ منابع، کار در محصولات و گزارش‌دهی |
| راهنمای [شروع ایجنت بعدی](NEXT_AGENT_START_HERE.md) | مأموریت جاری، نقطهٔ شروع و مرز ادامه |
| [تحویل اسکیل عمومی](AVATAR_BUILDER_SKILL_HANDOFF_FA.md) | بستهٔ 1.1.0 با ظاهر دلخواه و میزبان مستقل؛ تماس کفش/دست، احساسات، شواهد ۲۲ اکتبر و بازخوانی ۲۵ اکتبر |
| [آماده‌سازی Hybrid 0.1.2](AVATAR_HYBRID_RELEASE_PREPARATION_FA.md) | آواتار پذیرفته‌شده، کیت مستقل و تفکیک آماده‌سازی، ثبت محلی، push و Registry |
| [اجرای محلی و فیلم‌برداری](RUN_AVATAR_LAB_FA.md) | راه‌انداز ساخت از کد همین checkout، کنترل‌ها و محل گزارش خطا |
| [مرحلهٔ دوم: چهرهٔ تازه](AVATAR_HYBRID_PHASE2_FA.md) | چهرهٔ تازه با مرجع V1 و توپولوژی/احساسات V2، بدن/لباس/حرکت V1 و گردن پویا؛ ۱۵ آزمون و رندر واقعی؛ پذیرفته‌شده توسط مالک، تست متوقف، فقط محلی |
| [مرحلهٔ اول انتقال حرکت](AVATAR_MOTION_PHASE1_FA.md) | انتقال محلی V1 روی V2 و حفظ پرش؛ اصلاح پاشنه و هر پنج انگشت Stand/Walk/Run با ۱۵ آزمون و هفت capture پسین بررسی شده؛ آمادهٔ بازخورد مالک و بدون انتشار/Git |
| [طرح آواتار ترکیبی](AVATAR_HYBRID_DESIGN_FA.md) | خواستهٔ تازهٔ مالک، مبنای V1، صورت V2، انتقال پرش، گام نمونهٔ صورت و مرز امکانات آینده |
| [روند پروژه](PROJECT_HISTORY_FA.md) | ترتیب ساخت، پذیرش، آماده‌سازی 0.1.2، راه‌انداز محلی، اسکیل و تحویل مستندات تا ۲۵ اکتبر |
| گزارش [مقایسهٔ دو آواتار](AVATAR_COMPARISON_TEST_FA.md) | محیط مشترک فعلی، تعویض کنترل، اصلاح نمایش V1، شواهد آخرین ساخت و تأیید مالک/توقف تست |
| گزارش [تحویل پروژه](PROJECT_HANDOFF.md) | وضعیت واقعی، شواهد قبلی، محدودیت‌ها و وضعیت Git |
| گزارش [بررسی آواتار تحت وب](AVATAR_V2_WEBBASE_REVIEW_FA.md) | مبنای تازهٔ فاز دوم در AvatarMotionLab، معماری، مدل واقعی، آزمون امروز و ادامهٔ پیشنهادی |
| گزارش [استخراج، اصلاح و تست محلی V2](AVATAR_V2_LOCAL_TEST_FA.md) | خروجی مستقل، اصلاح کفش و زانو، سرعت، شواهد عددی/Desktop و ممنوعیت انتشار و ثبت Git |
| گزارش [آماده‌سازی انتشار V2](AVATAR_V2_RELEASE_PREPARATION_FA.md) | مرجع جاری نسخهٔ فنی 0.1.1، پوشهٔ Plugin و تحویل Git، اعتبارسنج artifact، نصب مستقل و حدود ادامه |
| سند [نسخه‌بندی](VERSIONING_FA.md) | تفاوت نسخهٔ محصول و فنی، مبنای ۱٫۰ و شاخهٔ ۲٫۰ |
| طرح [نسخهٔ دوم](AVATAR_V2_DESIGN_FA.md) | بررسی rig، معماری حرکت زنده، دو مسیر Quest و تصمیم‌های باز |
| برنامهٔ [مراحل و معیار پذیرش](AVATAR_V2_ROADMAP_FA.md) | ترتیب کار آینده، کیفیت deformation، آزمون VR و چندکاربره |
| معرفی [ریپوزیتوری](README.md) | نقشهٔ کلی پوشه‌ها و روش اجرای نسخهٔ فعلی |

متن کامل اسناد فعال نسخهٔ دوم در ریشه است. مسیرهای قبلی در `docs/v2.0` فقط به همین مراجع ارجاع می‌دهند؛ دو نسخهٔ مستقل از طرح نگهداری نکنید.

## شواهد و سوابق محفوظ

- اصلاح جاری پاشنه و دست: [۱۵ آزمون موفق](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/tests-final.log)، [ممیزی قبل](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/posture-before.json) و [بعد](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/posture-after.json). در پنج فاز Stand فاصلهٔ پاشنه پس از اصلاح حدود ۰٫۸۰۰۷ میلی‌متر است؛ قبل تا حدود ۱۵٫۸ میلی‌متر بود. حالت راحت هر پنج انگشت در Stand/Walk/Run اجرا می‌شود؛ HandRaise و پرش از این اصلاح دست معاف‌اند. هفت تصویر `after-*.jpg` با نماهای ثابت `before-*.jpg` در همان پوشه مرور شده‌اند؛ از جمله [پاشنه](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/after-heels.jpg)، [دست چپ](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/after-left-hand.jpg) و [دست راست](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/after-right-hand.jpg).
- خروجی عادی اصلاح‌شده: [تصویر نهایی](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/normal-final.jpg)، [اجرای ready](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/normal-dev.json)، [capture](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/normal-capture.json) و [راستی‌آزمایی نهایی](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/normal-verify.json)؛ preview جاری `pv_f7e9bf54cb644a819386b38ffe0fb76a` است. [validate](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/validate.json) و [doctor](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/doctor.json) موفق‌اند؛ تأیید نهایی مالک جداست.
- [نمایهٔ کامل شواهد اصلاح پاشنه و دست](avatar-lab/experiments/v1-motion/evidence/heel-hands-fix/fix-evidence-index.json): چهار تصویر قبل، هفت تصویر بعد و خروجی عادی؛ همراه hash کدها، رسیدها و حدود سنجش.

- آواتار ترکیبی: [ممیزی منابع واقعی و هش کانال‌ها](docs/reviews/2026-10-19-hybrid/source-audit.json) و [ابزار بازتولید](tools/audit-hybrid-sources.mjs)؛ این‌ها شواهد ساختاری‌اند و نتیجهٔ ساخت/رندر Hybrid نیستند.
- آزمایش جاری حرکت: [هشت آزمون موفق](avatar-lab/experiments/v1-motion/evidence/tests-final.log)، [تصویر ایستادهٔ مالک](avatar-lab/experiments/v1-motion/evidence/user-visible-standing.png)، [capture واقعی ایستاده](avatar-lab/experiments/v1-motion/evidence/inspection-01.jpg)، [رسید ready رسمی](avatar-lab/experiments/v1-motion/evidence/inspection-dev-after-visible.json) و [رسید capture](avatar-lab/experiments/v1-motion/evidence/inspection-capture-01.json). این شواهد هنوز پذیرش کامل همهٔ کلیپ‌ها نیستند.
- مرور تکمیلی حرکت: ۱۳ تصویر `review-*.jpg` و رسیدهای همان نام با `-dev-final.json` و `-capture.json` در `avatar-lab/experiments/v1-motion/evidence/`؛ از جمله [Walk](avatar-lab/experiments/v1-motion/evidence/review-walk-front.jpg)، [Run](avatar-lab/experiments/v1-motion/evidence/review-run-front.jpg)، [HandRaise](avatar-lab/experiments/v1-motion/evidence/review-handraise-front.jpg)، [Sitting](avatar-lab/experiments/v1-motion/evidence/review-sitting-front.jpg)، [نیم‌رخ](avatar-lab/experiments/v1-motion/evidence/review-walk-side.jpg) و [تعجب](avatar-lab/experiments/v1-motion/evidence/review-face-surprise.jpg).
- سنجش زندهٔ نمونه‌برداری: [تصویر probe](avatar-lab/experiments/v1-motion/evidence/body-probe-walk.jpg)، [رسید ready](avatar-lab/experiments/v1-motion/evidence/body-probe-walk-dev.json) و [رسید capture](avatar-lab/experiments/v1-motion/evidence/body-probe-walk-capture.json). نُه بردار اندام با دقت نمایش `0.000°` مطابق‌اند؛ این شاخص، یکسان بودن silhouette یا انگشت‌های بدون track را ثابت نمی‌کند. بالا رفتن و بازگشت پرش در UI دیده شد، اما تصویر ثابت اوج ثبت نشد؛ سنجش ۷۳ bone در آزمون تطبیقی است.
- خروجی عادی پیش از اصلاح پاشنه و دست: [تصویر](avatar-lab/experiments/v1-motion/evidence/normal-final.jpg)، [اجرای ready](avatar-lab/experiments/v1-motion/evidence/normal-dev-final.json)، [رسید capture](avatar-lab/experiments/v1-motion/evidence/normal-final-capture.json) و [راستی‌آزمایی](avatar-lab/experiments/v1-motion/evidence/normal-final-verify.json)؛ preview آن نسخه `pv_3fc0d90c3bf14ecfb48a3846a0296bdc` است و build دارای اصلاح تازه را تأیید نمی‌کند.
- [نمایهٔ کامل captureهای موفق این مرور](avatar-lab/experiments/v1-motion/evidence/visual-review-index.json) رسیدها و تصاویر واقعی حرکت، probe و خروجی عادی نهایی را به هم متصل می‌کند.
- مبنای نسخهٔ اول: [شرح مبنا](docs/releases/v1.0/BASELINE_FA.md)، [آزمون‌های ۷ اکتبر](docs/releases/v1.0/VERIFICATION_FA.md)، [فهرست هش فایل‌ها](docs/releases/v1.0/inventory.json) و [بررسی ساختاری rig](docs/releases/v1.0/avatar03-rig-audit.json).
- تحویل پیش از نسخهٔ دوم: [گزارش نسخهٔ اول](docs/archive/PROJECT_HANDOFF_2026-10-07_V1.md) و [راهنمای پیشین](docs/archive/NEXT_AGENT_START_HERE_2026-10-07_V1.md).
- سابقهٔ توسعه و محیط‌ها: [گزارش ۲ اکتبر](docs/archive/PROJECT_HANDOFF_2026-10-02.md) و شواهد داخل `avatar-lab/evidence`.
- قرارداد فعلی پلاگین: [قرارداد اتصال](آواتار/integration.md). قواعد و skill هر محصول در همان پوشه باقی می‌مانند؛ این نمایه جایگزین خواندن آن‌ها پیش از کار اجرایی نیست.

## اعتبار زمانی و وضعیت تحویل

مالک در ۱۹ اکتبر ثبت و push تحویل پذیرفته‌شدهٔ قبلی به GitHub را مجاز کرد و commit کد `c557934` روی سرور تأیید شد. منع قبلی Git در گزارش‌های ۱۶/۱۷ اکتبر، سابقهٔ همان مرحله است. این مجوز، انتشار Registry یا ثبت آزمایش جاری انتقال حرکت نیست. کپی تحویل با محیط مقایسه هماهنگ و میزبان تک‌آواتار قبلی بایگانی شد؛ نتیجه و رسید سرور در گزارش جاری ثبت‌اند. آزمون‌های عملکردی آن تحویل متعلق به ۱۷ اکتبرند و برای ارسال Git تکرار نشدند. هشت آزمون و رندر ایستادهٔ آزمایش حرکت به ۱۹ اکتبر و خروجی مستقل تعلق دارند.

شواهد مدل قبلی، هشت آزمون نسخهٔ اول و read-back ریپوزیتوری مربوط به ۲۰۲۶/۱۰/۰۷ هستند. در تحویل نخست ۱۶ اکتبر فقط اسناد سامان‌دهی شدند. پس از آن، مالک پروژهٔ مستقل وب را معرفی کرد؛ ۳۶ آزمون آن و اجرای محدود مرورگر در همین روز بررسی شدند. [شواهد بررسی وب](docs/reviews/2026-10-16-webbase/validation.json) از آزمون‌های قبلی جدا هستند. آزمون Quest و استعلام Registry تازه انجام نشد.

سابقهٔ استخراج مستقل وب، اصلاح پا/کفش و زانو و افزایش سرعت در [گزارش تست محلی V2](AVATAR_V2_LOCAL_TEST_FA.md) آمده است؛ وضعیت آزمون و مرز تأیید آن ساخت با آزمایش جاری انتقال حرکت جداست. مدل وب زنجیرهٔ هر پنج انگشت را دارد؛ دامنهٔ رهگیری زنده و مسیر Quest مستقل یا PC همچنان جداگانه مطرح‌اند. برای آزمایش جاری، Git و آماده‌سازی انتشار خواسته نشده‌اند و مرحلهٔ دوم صورت/لباس هنوز آغاز نشده است.
