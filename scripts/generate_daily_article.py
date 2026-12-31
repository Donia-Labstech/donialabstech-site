#!/usr/bin/env python3
"""
generate_daily_article.py v4 — سلسلة "الذكاء يربح" + منتجات DONIA LABS TECH
------------------------------------------------------------------------------
جدول النشر: الاثنين والخميس فقط (مرتان في الأسبوع)
  الاثنين → سلسلة "الذكاء يربح": أداة AI + كيف تكسب منها (ai_earn)
  الخميس  → منتجات DONIA LABS TECH (products): المنتجات الجديدة أولاً، من products.json

v5: يقرأ المنتجات من products.json، ويضع روابط العمولة من affiliates.json
    بذكاء (عرض أو عرضان مناسبان فقط + سطر إفصاح)، ويقترح منتج DONIA مناسباً.

كل حلقة = أداة ذكاء اصطناعي + طريقة ربح عملية مباشرة
مع الترويج الطبيعي لمتجر DONIA LABS TECH على Payhip

Required env var:
  DEEPSEEK_API_KEY — set as GitHub secret

Run by: .github/workflows/generate-article.yml (Mon + Thu 07:00 UTC)
"""
import json, os, re, sys, urllib.request, urllib.error
from datetime import datetime, timezone

REPO_ROOT      = os.path.join(os.path.dirname(__file__), "..")
BLOG_DIR       = os.path.join(REPO_ROOT, "blog")
SITE_URL       = "https://donialabstech.online"
AUTHOR_NAME    = "Daoud Touina"
AUTHOR_TITLE   = "رائد أعمال | مؤسس مختبر الأفكار الذكية وقائد المشاريع"
MAX_ARTICLES   = 60

# ─── سلسلة "الذكاء يربح" — 20 حلقة (Mon + Thu) ────────────────────────────────
# كل حلقة: أداة AI واحدة + طريقة ربح عملية — تُكمل بعضها كحلقات متسلسلة
TOPIC_ROTATION = {
    # Area ai_earn — سلسلة "الذكاء يربح" (days: Mon, Thu)
    "ai_earn": [
        # الحلقة 1
        "الحلقة 1 | الذكاء يربح: ChatGPT — كيف تكسب من كتابة المحتوى العربي بـ AI",
        # الحلقة 2
        "الحلقة 2 | الذكاء يربح: Canva AI — بيع تصاميم احترافية على Fiverr بدون خبرة مسبقة",
        # الحلقة 3
        "الحلقة 3 | الذكاء يربح: كيف حوّلت أداة AI إلى منتج رقمي أبيعه على Payhip — تجربتي مع CALCTER PRO",
        # الحلقة 4
        "الحلقة 4 | الذكاء يربح: Midjourney — بيع صور الذكاء الاصطناعي وكسب مئات الدولارات",
        # الحلقة 5
        "الحلقة 5 | الذكاء يربح: DeepSeek — بناء خدمة ترجمة وكتابة مدفوعة بالذكاء الاصطناعي",
        # الحلقة 6
        "الحلقة 6 | الذكاء يربح: ElevenLabs — كسب المال من تحويل النص لصوت عربي احترافي",
        # الحلقة 7
        "الحلقة 7 | الذكاء يربح: HeyGen — صناعة فيديوهات AI بدون كاميرا وبيعها للشركات",
        # الحلقة 8
        "الحلقة 8 | الذكاء يربح: Gamma.app — بناء عروض تقديمية بالذكاء الاصطناعي وبيعها",
        # الحلقة 9
        "الحلقة 9 | الذكاء يربح: Payhip — بناء متجرك الرقمي من الصفر وبيع منتجاتك للعالم",
        # الحلقة 10
        "الحلقة 10 | الذكاء يربح: Make.com — بناء أتمتة ذكية وبيعها للمشاريع الصغيرة",
        # الحلقة 11
        "الحلقة 11 | الذكاء يربح: Notion AI — خدمة إدارة أعمال بالذكاء الاصطناعي تبدأ بها اليوم",
        # الحلقة 12
        "الحلقة 12 | الذكاء يربح: Remove.bg — خدمة بسيطة ودخل حقيقي من تحرير الصور",
        # الحلقة 13
        "الحلقة 13 | الذكاء يربح: GitHub Copilot — مضاعفة إنتاجيتك كمطور وتقديم خدمات أسرع",
        # الحلقة 14
        "الحلقة 14 | الذكاء يربح: Perplexity AI — بناء خدمة بحث وتقارير للشركات بالذكاء الاصطناعي",
        # الحلقة 15
        "الحلقة 15 | الذكاء يربح: Runway ML — توليد فيديوهات احترافية بالذكاء الاصطناعي وبيعها",
        # الحلقة 16
        "الحلقة 16 | الذكاء يربح: Claude — بناء وكيل ذكي لعملك يعمل 24 ساعة",
        # الحلقة 17
        "الحلقة 17 | الذكاء يربح: Zapier — أتمتة أعمال عملائك وتحصيل اشتراك شهري",
        # الحلقة 18
        "الحلقة 18 | الذكاء يربح: Descript — تحرير الفيديو بالذكاء الاصطناعي وبناء خدمة بودكاست",
        # الحلقة 19
        "الحلقة 19 | الذكاء يربح: AI Agents — بناء وكلاء ذكيين للشركات الصغيرة وكسب دخل متكرر",
        # الحلقة 20
        "الحلقة 20 | الذكاء يربح: تلخيص الموسم — 20 أداة AI + 20 طريقة ربح + خطوتك التالية",
    ],

    # Area A — Digital Marketing & Community (days: Mon, Thu)
    "marketing": [
        "كيف تستثمر المحتوى المرئي لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر الفيديوهات القصيرة لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر التصميم البصري للمنشورات لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر الرسائل الإخبارية (Newsletter) لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر التعليقات والتفاعل لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر المسابقات الرقمية لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر الشراكات مع المؤثرين المحليين لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر البث المباشر لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر الاستطلاعات التفاعلية لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر المحتوى التعليمي المجاني لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر قصص العملاء (Case Studies) لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر الرسائل الصوتية لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر مجموعات فيسبوك النشطة لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر قنوات تيليغرام لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر حسابات إنستغرام التجارية لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر تحسين محركات البحث المحلي لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر الكلمات المفتاحية العربية لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر تحليل المنافسين لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر جدولة المحتوى الأسبوعي لزيادة مبيعاتك دون ميزانية كبيرة",
        "كيف تستثمر إعادة توظيف المحتوى القديم لزيادة مبيعاتك دون ميزانية كبيرة",
        "دليلك العملي لبناء استراتيجية المحتوى المرئي من الصفر",
        "دليلك العملي لبناء استراتيجية الفيديوهات القصيرة من الصفر",
        "دليلك العملي لبناء استراتيجية التصميم البصري للمنشورات من الصفر",
        "دليلك العملي لبناء استراتيجية الرسائل الإخبارية (Newsletter) من الصفر",
        "دليلك العملي لبناء استراتيجية التعليقات والتفاعل من الصفر",
        "دليلك العملي لبناء استراتيجية المسابقات الرقمية من الصفر",
        "دليلك العملي لبناء استراتيجية الشراكات مع المؤثرين المحليين من الصفر",
        "دليلك العملي لبناء استراتيجية البث المباشر من الصفر",
        "دليلك العملي لبناء استراتيجية الاستطلاعات التفاعلية من الصفر",
        "دليلك العملي لبناء استراتيجية المحتوى التعليمي المجاني من الصفر",
        "دليلك العملي لبناء استراتيجية قصص العملاء (Case Studies) من الصفر",
        "دليلك العملي لبناء استراتيجية الرسائل الصوتية من الصفر",
        "دليلك العملي لبناء استراتيجية مجموعات فيسبوك النشطة من الصفر",
        "دليلك العملي لبناء استراتيجية قنوات تيليغرام من الصفر",
        "دليلك العملي لبناء استراتيجية حسابات إنستغرام التجارية من الصفر",
        "دليلك العملي لبناء استراتيجية تحسين محركات البحث المحلي من الصفر",
        "دليلك العملي لبناء استراتيجية الكلمات المفتاحية العربية من الصفر",
        "دليلك العملي لبناء استراتيجية تحليل المنافسين من الصفر",
        "دليلك العملي لبناء استراتيجية جدولة المحتوى الأسبوعي من الصفر",
        "دليلك العملي لبناء استراتيجية إعادة توظيف المحتوى القديم من الصفر",
        "خمس خطوات لتحويل المحتوى المرئي إلى مصدر عملاء دائم",
        "خمس خطوات لتحويل الفيديوهات القصيرة إلى مصدر عملاء دائم",
        "خمس خطوات لتحويل التصميم البصري للمنشورات إلى مصدر عملاء دائم",
        "خمس خطوات لتحويل الرسائل الإخبارية (Newsletter) إلى مصدر عملاء دائم",
        "خمس خطوات لتحويل التعليقات والتفاعل إلى مصدر عملاء دائم",
        "خمس خطوات لتحويل المسابقات الرقمية إلى مصدر عملاء دائم",
        "خمس خطوات لتحويل الشراكات مع المؤثرين المحليين إلى مصدر عملاء دائم",
        "خمس خطوات لتحويل البث المباشر إلى مصدر عملاء دائم",
        "خمس خطوات لتحويل الاستطلاعات التفاعلية إلى مصدر عملاء دائم",
        "خمس خطوات لتحويل المحتوى التعليمي المجاني إلى مصدر عملاء دائم",
    ],
    # Area B — Platform Building & Technology (days: Tue, Fri)
    "tech": [
        "لماذا تحتاج منصتك إلى قواعد البيانات السحابية قبل التوسع",
        "لماذا تحتاج منصتك إلى واجهات برمجة التطبيقات (API) قبل التوسع",
        "لماذا تحتاج منصتك إلى التصميم المتجاوب قبل التوسع",
        "لماذا تحتاج منصتك إلى تحسين سرعة التحميل قبل التوسع",
        "لماذا تحتاج منصتك إلى الاستضافة السحابية قبل التوسع",
        "لماذا تحتاج منصتك إلى النسخ الاحتياطي التلقائي قبل التوسع",
        "لماذا تحتاج منصتك إلى المصادقة الثنائية قبل التوسع",
        "لماذا تحتاج منصتك إلى أنظمة إدارة المحتوى قبل التوسع",
        "لماذا تحتاج منصتك إلى تطبيقات الويب التقدمية (PWA) قبل التوسع",
        "لماذا تحتاج منصتك إلى أتمتة العمليات الداخلية قبل التوسع",
        "لماذا تحتاج منصتك إلى لوحات التحكم الذكية قبل التوسع",
        "لماذا تحتاج منصتك إلى تكامل أنظمة الدفع الإلكتروني قبل التوسع",
        "لماذا تحتاج منصتك إلى بنية المنصات متعددة اللغات قبل التوسع",
        "لماذا تحتاج منصتك إلى اختبار الأداء قبل الإطلاق قبل التوسع",
        "لماذا تحتاج منصتك إلى الترحيل الآمن بين الخوادم قبل التوسع",
        "لماذا تحتاج منصتك إلى بروتوكولات التشفير قبل التوسع",
        "لماذا تحتاج منصتك إلى أنظمة التنبيهات الذكية قبل التوسع",
        "لماذا تحتاج منصتك إلى توثيق الكود للفرق التقنية قبل التوسع",
        "لماذا تحتاج منصتك إلى التكامل مع أدوات الذكاء الاصطناعي قبل التوسع",
        "لماذا تحتاج منصتك إلى بنية الميكروسيرفيس المبسطة قبل التوسع",
        "دليل مبسط لفهم قواعد البيانات السحابية حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم واجهات برمجة التطبيقات (API) حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم التصميم المتجاوب حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم تحسين سرعة التحميل حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم الاستضافة السحابية حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم النسخ الاحتياطي التلقائي حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم المصادقة الثنائية حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم أنظمة إدارة المحتوى حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم تطبيقات الويب التقدمية (PWA) حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم أتمتة العمليات الداخلية حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم لوحات التحكم الذكية حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم تكامل أنظمة الدفع الإلكتروني حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم بنية المنصات متعددة اللغات حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم اختبار الأداء قبل الإطلاق حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم الترحيل الآمن بين الخوادم حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم بروتوكولات التشفير حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم أنظمة التنبيهات الذكية حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم توثيق الكود للفرق التقنية حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم التكامل مع أدوات الذكاء الاصطناعي حتى لو لم تكن مبرمجاً",
        "دليل مبسط لفهم بنية الميكروسيرفيس المبسطة حتى لو لم تكن مبرمجاً",
        "كيف يؤثر قواعد البيانات السحابية على تجربة عملائك مباشرة",
        "كيف يؤثر واجهات برمجة التطبيقات (API) على تجربة عملائك مباشرة",
        "كيف يؤثر التصميم المتجاوب على تجربة عملائك مباشرة",
        "كيف يؤثر تحسين سرعة التحميل على تجربة عملائك مباشرة",
        "كيف يؤثر الاستضافة السحابية على تجربة عملائك مباشرة",
        "كيف يؤثر النسخ الاحتياطي التلقائي على تجربة عملائك مباشرة",
        "كيف يؤثر المصادقة الثنائية على تجربة عملائك مباشرة",
        "كيف يؤثر أنظمة إدارة المحتوى على تجربة عملائك مباشرة",
        "كيف يؤثر تطبيقات الويب التقدمية (PWA) على تجربة عملائك مباشرة",
        "كيف يؤثر أتمتة العمليات الداخلية على تجربة عملائك مباشرة",
    ],
    # Area C — Entrepreneurship & AI Business (days: Wed, Sat)
    "entrepreneurship": [
        "كيف تبني دراسة جدوى مصغرة تناسب واقع السوق الجزائري",
        "كيف تبني نموذج العمل التجاري (Business Model) تناسب واقع السوق الجزائري",
        "كيف تبني التمويل الذاتي تناسب واقع السوق الجزائري",
        "كيف تبني الشراكات الاستراتيجية تناسب واقع السوق الجزائري",
        "كيف تبني إدارة التدفق النقدي تناسب واقع السوق الجزائري",
        "كيف تبني توسيع فريق العمل عن بعد تناسب واقع السوق الجزائري",
        "كيف تبني بناء علامة تجارية موثوقة تناسب واقع السوق الجزائري",
        "كيف تبني التفاوض مع الموردين تناسب واقع السوق الجزائري",
        "كيف تبني تقييم فرص السوق الجزائري تناسب واقع السوق الجزائري",
        "كيف تبني إدارة الوقت كمؤسس منفرد تناسب واقع السوق الجزائري",
        "كيف تبني قرارات التسعير الصعبة تناسب واقع السوق الجزائري",
        "كيف تبني التعامل مع أول فشل مشروع تناسب واقع السوق الجزائري",
        "كيف تبني بناء عرض قيمة واضح تناسب واقع السوق الجزائري",
        "كيف تبني استراتيجية الخروج (Exit Strategy) تناسب واقع السوق الجزائري",
        "كيف تبني التحول من فريلانسر إلى شركة تناسب واقع السوق الجزائري",
        "كيف تبني إدارة العملاء الصعبين باحترافية تناسب واقع السوق الجزائري",
        "كيف تبني بناء فريق مبيعات صغير وفعّال تناسب واقع السوق الجزائري",
        "كيف تبني استخدام الذكاء الاصطناعي في اتخاذ القرار تناسب واقع السوق الجزائري",
        "كيف تبني أتمتة خدمة العملاء بالذكاء الاصطناعي تناسب واقع السوق الجزائري",
        "كيف تبني قياس العائد على الاستثمار في المشاريع الرقمية تناسب واقع السوق الجزائري",
        "أهم الدروس المستفادة حول دراسة جدوى مصغرة من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول نموذج العمل التجاري (Business Model) من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول التمويل الذاتي من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول الشراكات الاستراتيجية من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول إدارة التدفق النقدي من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول توسيع فريق العمل عن بعد من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول بناء علامة تجارية موثوقة من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول التفاوض مع الموردين من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول تقييم فرص السوق الجزائري من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول إدارة الوقت كمؤسس منفرد من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول قرارات التسعير الصعبة من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول التعامل مع أول فشل مشروع من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول بناء عرض قيمة واضح من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول استراتيجية الخروج (Exit Strategy) من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول التحول من فريلانسر إلى شركة من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول إدارة العملاء الصعبين باحترافية من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول بناء فريق مبيعات صغير وفعّال من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول استخدام الذكاء الاصطناعي في اتخاذ القرار من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول أتمتة خدمة العملاء بالذكاء الاصطناعي من تجارب رواد أعمال حقيقيين",
        "أهم الدروس المستفادة حول قياس العائد على الاستثمار في المشاريع الرقمية من تجارب رواد أعمال حقيقيين",
        "متى يجب أن تفكر جدياً في دراسة جدوى مصغرة",
        "متى يجب أن تفكر جدياً في نموذج العمل التجاري (Business Model)",
        "متى يجب أن تفكر جدياً في التمويل الذاتي",
        "متى يجب أن تفكر جدياً في الشراكات الاستراتيجية",
        "متى يجب أن تفكر جدياً في إدارة التدفق النقدي",
        "متى يجب أن تفكر جدياً في توسيع فريق العمل عن بعد",
        "متى يجب أن تفكر جدياً في بناء علامة تجارية موثوقة",
        "متى يجب أن تفكر جدياً في التفاوض مع الموردين",
        "متى يجب أن تفكر جدياً في تقييم فرص السوق الجزائري",
        "متى يجب أن تفكر جدياً في إدارة الوقت كمؤسس منفرد",
    ],

    # Area D — DONIA LABS TECH Products (day: Sun = weekday 6)
    # مقالات موجّهة مباشرة لعملاء كل منتج — تعريف، مزايا، دعوة للتجربة
    "products": [
        # ── DONIA SMART SCHOOL ──────────────────────────────────────────────
        "DONIA SMART SCHOOL: كيف يوفّر نظام الحضور الرقمي 3 ساعات يومياً على المدير الجزائري",
        "تتبع التلاميذ بـ GPS: هل يحق للمدير معرفة أين ذهب تلميذه وكيف يفعل ذلك قانونياً؟",
        "مقارنة بين السجل الورقي و DONIA SMART SCHOOL: أيهما يخدم فعلاً المدير الجزائري؟",
        "بوابة الأولياء الرقمية: كيف يتابع ولي الأمر غيابات ونتائج ابنه دون زيارة المدرسة",
        "الحضور بالبصمة أو البطاقة: تقنية تُنهي فوضى دفتر الغياب في المؤسسات الجزائرية",
        "مساعد المدير الذكي في DSS: كيف يُنجز تقرير التسيير 9.1 في أقل من 10 دقائق",

        # ── IntelliCore ─────────────────────────────────────────────────────
        "IntelliCore: لماذا فكرتك تستحق مجلس خبراء وليس مجرد رأي صاحب في المقهى",
        "البصمة الرقمية SHA-256: كيف تحمي فكرتك قبل أن تشاركها مع أي مستثمر",
        "من فكرة إلى مشروع: رحلة شاب جزائري مع IntelliCore من التفكير إلى العرض الاستثماري",
        "6 خبراء ذكاء اصطناعي يناقشون فكرتك: ما الذي يُقدّمه IntelliCore ولا يقدّمه أي مستشار بشري",
        "كيف يبني IntelliCore بنك أفكار آمن يحميك من سرقة الأفكار في السوق الجزائري",
        # ── CALCTER PRO ─────────────────────────────────────────────────────
        "CALCTER PRO: الحاسبة الرقمية الاحترافية التي تدعم الأرقام العربية والأوروبية معاً",
        "كيف يوفّر CALCTER PRO وقتك في الحسابات اليومية بين صيغتي الأرقام",
        "CALCTER PRO: منتج رقمي جزائري تشتريه مرة وتستخدمه مدى الحياة",
        # ── QualTech ────────────────────────────────────────────────────────
        "QualTech: عندما يبدأ الذكاء الاصطناعي يفهم أرضك أكثر منك ويُخبرك بما تحتاجه",
        "مستشعرات NPK و pH: كيف تعرف تربتك ماذا تريد قبل أن يموت الزرع",
        "الري التلقائي بـ ESP32: كيف توفّر 40% من المياه دون أن تكون مهندساً",
        "QualTech بدون إنترنت: تقنية IoT تعمل في الحقل الجزائري حتى في المناطق النائية",
        "الفلاح الجزائري والذكاء الاصطناعي: كيف يُغيّر QualTech معادلة الزراعة التقليدية",

        # ── DONIA VOTE ──────────────────────────────────────────────────────
        "DONIA VOTE: كيف تبني موقع قائمتك الانتخابية في 15 دقيقة بدون مبرمج ولا مصمم",
        "الحضور الرقمي في محليات 2026: لماذا القائمة بدون موقع كالمرشح بدون برنامج",
        "ملصقات QR في الحملة الانتخابية: تقنية بسيطة تضاعف وصولك للناخبين بدون تكلفة إضافية",
        "مواعيد التجمعات ونتائج الانتخابات: كيف يُدير DONIA VOTE تواصل القائمة مع المواطنين",

        # ── مساعد المدير الذكي ──────────────────────────────────────────────
        "مساعد المدير الذكي: تقرير التسيير 9.1 في 5 دقائق بدل 5 ساعات من العمل الورقي",
        "استدعاء الأولياء بالذكاء الاصطناعي: كيف يكتب لك المساعد الرسالة بالصيغة الرسمية",
        "محضر الاجتماع التلقائي: أداة تُغيّر طريقة عمل كل مدير ومستشار تربوي جزائري",
        "كل المراسلات الإدارية بضغطة زر: ما الذي يُنجزه مساعد المدير الذكي خلال يوم عمل واحد",

        # ── DoniaNova / عامة ────────────────────────────────────────────────
        "DONIA LABS TECH: قصة شركة ناشئة جزائرية تبني الذكاء الاصطناعي لمشاكل حقيقية",
        "لماذا نبني منتجات جزائرية بدل استيراد حلول أجنبية لا تفهم واقعنا ولا لغتنا",
        "5 منتجات رقمية جزائرية من DONIA LABS TECH تحتاجها قبل نهاية 2026",
    ],
}

AR_MONTHS = {1:"جانفي",2:"فيفري",3:"مارس",4:"أفريل",5:"ماي",6:"جوان",
             7:"جويلية",8:"أوت",9:"سبتمبر",10:"أكتوبر",11:"نوفمبر",12:"ديسمبر"}
AR_DAYS   = ["الإثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد"]

IMAGE_POOL = {
    "ai_earn":         "https://images.unsplash.com/photo-1677442135703-1787eea5ce01?w=1200&q=80",
    "marketing":       "https://images.unsplash.com/photo-1552664730-d307ca884978?w=1200&q=80",
    "tech":            "https://images.unsplash.com/photo-1555949963-aa79dcee981c?w=1200&q=80",
    "entrepreneurship":"https://images.unsplash.com/photo-1559136555-9303baea8ebd?w=1200&q=80",
    "products":        "https://images.unsplash.com/photo-1677442135703-1787eea5ce01?w=1200&q=80",
}

# ─── منتجات DONIA LABS TECH من products.json (مصدر واحد) ─────────────────────
def _load_json(name, default):
    try:
        with open(os.path.join(REPO_ROOT, name), encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"::warning::{name}: {e}")
        return default

PRODUCTS   = _load_json("products.json", {"products": []}).get("products", [])
AFFILIATES = _load_json("affiliates.json", {"offers": []})

def short_name(p):
    return p["name"]["en"].split("—")[0].strip()

def product_page(p):
    if p.get("kind") == "app":
        return f"{SITE_URL}/apps/{p['app_id']}.html"
    return f"{SITE_URL}/products/{p['slug']}.html"

# ─── تطبيقات Google Play من apps.json ────────────────────────────────────────
# تطبيق مرتبط بمنتج (حقل product) يضيف رابط الاختبار/المتجر إلى ذلك المنتج.
# تطبيق غير مرتبط يدخل دورة المقالات كمنتج مستقل صفحته apps/<id>.html.
# التطبيق الجديد (أُضيف خلال 30 يوماً) يأخذ أولوية «الجديد أولاً» مثل المنتجات.
APPS_DATA = _load_json("apps.json", {"apps": []})
TESTERS_PAGE = APPS_DATA.get("testers", {}).get("page", f"{SITE_URL}/testers/")
APP_STATUS_AR = {"open": "في الاختبار المغلق على Google Play (الانضمام مفتوح ومجاني)",
                 "review": "في الاختبار المغلق، ينتظر موافقة Google (يمكن الانضمام إلى مجموعة المختبرين الآن)",
                 "live": "منشور للجميع على Google Play", "soon": "قيد التطوير"}

def _recent(date_str, days=30):
    try:
        return (datetime.now(timezone.utc) - datetime.fromisoformat(date_str).replace(tzinfo=timezone.utc)).days <= days
    except (TypeError, ValueError):
        return False

def _app_fields(a):
    st = a.get("status")
    return {"app_status": APP_STATUS_AR.get(st, ""), "app_store": a.get("store") if st == "live" else None,
            "app_join": a.get("join") if st in ("open", "review") else None,
            "app_page": f"{SITE_URL}/apps/{a['id']}.html"}

for _a in APPS_DATA.get("apps", []):
    if _a.get("status") in ("hidden", "soon"):
        continue
    _p = next((p for p in PRODUCTS if p.get("slug") == _a.get("product")), None)
    if _p:
        _p.update(_app_fields(_a))
        if _recent(_a.get("added")) and not _p.get("isNew"):
            _p["isNew"], _p["added"] = True, _a.get("added")
    else:
        PRODUCTS.append({"slug": "app-" + _a["id"], "kind": "app", "app_id": _a["id"],
            "name": {"ar": _a["name"]["ar"], "en": _a["name"]["en"].replace("–", "—")},
            "cat": {"ar": "تطبيق أندرويد على Google Play"}, "desc": _a["desc"],
            "url": _a.get("store") if _a.get("status") == "live" else None,
            "status": "live", "isNew": _recent(_a.get("added")), "added": _a.get("added", ""),
            "features": _a.get("features", []), "audience": _a.get("audience", ""),
            "keywords": _a.get("keywords", []), **_app_fields(_a)})

LIVE_PRODUCTS = [p for p in PRODUCTS if p.get("status") != "soon"]

# روابط المنتجات — تُضمَّن في prompt قسم products و ai_earn
PRODUCT_LINKS = {short_name(p): (p.get("url") or product_page(p)) for p in LIVE_PRODUCTS}
PRODUCT_LINKS.setdefault("CALCTER PRO", "https://payhip.com/DONIALABSTECH")

PAYHIP_STORE = "https://payhip.com/DONIALABSTECH"

def ar_date(dt):
    return f"{AR_DAYS[dt.weekday()]}، {dt.day} {AR_MONTHS[dt.month]} {dt.year}"

def pick_area_and_topic(existing_titles, now):
    """Pick topic area based on weekday, then rotate through unused topics."""
    weekday = now.weekday()  # 0=Mon … 6=Sun
    if weekday == 0:        area = "ai_earn"       # الاثنين = سلسلة "الذكاء يربح"
    elif weekday == 3:      area = "products"      # الخميس = منتجات DONIA (الجديدة أولاً)
    elif weekday in (1, 4): area = "tech"
    elif weekday == 6:      area = "products"       # الأحد = منتجات DONIA LABS TECH (إن شُغّل يدوياً)
    else:                   area = "entrepreneurship"

    forced_area  = (os.environ.get("FORCED_AREA") or area).strip()
    forced_topic = os.environ.get("FORCED_TOPIC")
    if forced_area == "products":
        product = find_product(forced_topic) if forced_topic else None
        if forced_topic:
            return forced_area, forced_topic, product
        topic, product = pick_product_topic(existing_titles)
        if topic:
            return forced_area, topic, product
    if forced_topic:
        return forced_area, forced_topic, None

    pool       = TOPIC_ROTATION.get(forced_area) or TOPIC_ROTATION["ai_earn"]
    candidates = [t for t in pool if t not in existing_titles]
    if not candidates:
        candidates = pool  # All used — restart cycle
    import random; random.shuffle(candidates)
    return forced_area, candidates[0], None

# ─── اختيار المنتج: الجديد أولاً ─────────────────────────────────────────────
# كل منتج جديد (isNew) يأخذ حتى NEW_PRODUCT_ARTICLES مقالات بزوايا مختلفة قبل أن
# يعود الوكيل إلى بقية المنتجات بالتناوب (الأقل مقالات أولاً).
NEW_PRODUCT_ARTICLES = 3
PRODUCT_ANGLES = [
    "ما هو {name}؟ المشكلة التي يحلّها وكيف يعمل",
    "دليل البدء مع {name} خطوة بخطوة: من أول دخول إلى أول نتيجة",
    "قبل وبعد {name}: كيف يتغيّر يوم العمل مقارنة بالطريقة التقليدية",
    "أسئلة شائعة عن {name} وأجوبتها الواضحة",
    "5 مواقف يومية يوفّر فيها {name} الوقت والجهد",
]

def count_articles_about(p, titles):
    key = short_name(p).lower()
    return sum(1 for t in titles if key in t.lower())

def find_product(text):
    t = (text or "").lower()
    for p in sorted(LIVE_PRODUCTS, key=lambda x: -len(short_name(x))):
        if short_name(p).lower() in t:
            return p
    return None

def pick_product_topic(existing_titles):
    cands = [p for p in LIVE_PRODUCTS if p.get("desc", {}).get("ar")]
    if not cands:
        return None, None
    counts = {p["slug"]: count_articles_about(p, existing_titles) for p in cands}
    fresh = [p for p in cands if p.get("isNew") and counts[p["slug"]] < NEW_PRODUCT_ARTICLES]
    if fresh:
        fresh.sort(key=lambda p: (counts[p["slug"]], p.get("added", "")), reverse=False)
        # الأحدث إضافةً أولاً عند تساوي العدد
        low = min(counts[p["slug"]] for p in fresh)
        prod = sorted([p for p in fresh if counts[p["slug"]] == low], key=lambda p: p.get("added", ""), reverse=True)[0]
    else:
        prod = sorted(cands, key=lambda p: (counts[p["slug"]], p.get("added", "")))[0]
    n = counts[prod["slug"]]
    aud = prod.get("audience") or "المستخدمين"
    aud = aud.split("،")[0].split(" من ")[0].strip()
    angle = PRODUCT_ANGLES[n % len(PRODUCT_ANGLES)].format(name=short_name(prod), aud=aud)
    return angle, prod

def build_prompt(topic, area, date_str, product=None):
    # سلسلة "الذكاء يربح" — حلقة تجمع أداة AI + طريقة ربح + ترويج لمتجر Payhip
    if area == "ai_earn":
        calcter_url = PRODUCT_LINKS["CALCTER PRO"]
        return f"""أنت كاتب محتوى متخصص في الذكاء الاصطناعي والربح الرقمي، تكتب لمدونة DONIA LABS TECH.
اكتب حلقة من سلسلة "الذكاء يربح" حول: "{topic}"
تاريخ اليوم: {date_str}

السياق — سلسلة "الذكاء يربح":
- سلسلة حلقات متسلسلة تجمع أداة AI واحدة + طريقة ربح عملية مباشرة
- الجمهور: شباب جزائري وعربي يريد الربح من الإنترنت بأدوات الذكاء الاصطناعي
- الهدف: إلهام + خطوات عملية + ترويج طبيعي لمنتجات DONIA LABS TECH

روابط مهمة (استخدمها بشكل طبيعي في المحتوى):
  • CALCTER PRO (حاسبة رقمية، منتج رقمي فوري): {calcter_url}
  • متجر DONIA LABS TECH الرقمي: {PAYHIP_STORE}

القواعد الإلزامية:
- ابدأ بسؤال استفزازي أو قصة قصيرة تُشوّق القارئ
- اشرح الأداة المذكورة في العنوان: ما هي، لماذا مفيدة، كيف تبدأ بها مجاناً أو بتكلفة بسيطة
- اشرح طريقة الربح خطوة بخطوة (3-5 خطوات عملية)
- اذكر أرقاماً واقعية أو تقريبية (دخل، وقت، تكلفة)
- إذا كانت الحلقة رقم 3 أو تذكر Payhip: اذكر CALCTER PRO مع رابطه كمثال ملهم
- في الخاتمة: دعوة لزيارة متجر {PAYHIP_STORE} لاكتشاف المنتجات الرقمية
- لا تبدأ بـ "في عصر..." أو عبارات مبهمة
- أسلوب مباشر وحماسي ومُحفّز

أعد الإجابة بهذا الشكل فقط (بدون أي نص إضافي):

عنوان: <عنوان جذاب يذكر الأداة وطريقة الربح>
ملخص: <جملتان تُشوّقان وتذكران الفائدة العملية>
وسوم: <3 وسوم مفصولة بفاصلة تشمل اسم الأداة و#الذكاء_يربح>
---
<محتوى Markdown: يبدأ بـ ## (لا #)، 4-5 أقسام، 600-800 كلمة، يختتم برابط المتجر>"""

    # قسم المنتجات — مقال عن منتج واحد من بيانات products.json فقط
    if area == "products":
        if product:
            feats = "\n".join(f"  - {f}" for f in product.get("features", [])) or "  - (لا توجد قائمة مزايا: اعتمد على الوصف فقط)"
            facts = f"""بيانات المنتج (المصدر الوحيد المسموح به):
  • الاسم: {short_name(product)} ({product['name']['ar']})
  • الفئة: {product['cat']['ar']}
  • الوصف: {product['desc']['ar']}
  • الجمهور: {product.get('audience', 'غير محدد')}
  • المزايا:
{feats}
  • صفحة المنتج على موقعنا: {product_page(product)}
  • رابط المنتج نفسه: {product.get('url') or 'غير متاح بعد'}"""
            if product.get("app_page"):
                facts += f"""
  • تطبيق أندرويد على Google Play: {product['app_status']}
  • صفحة التطبيق على موقعنا: {product['app_page']}"""
                if product.get("app_join"):
                    facts += f"""
  • رابط الانضمام إلى الاختبار على Google Play: {product['app_join']}
  • صفحة «كن مختبراً» (الخطوات الثلاث: انضم إلى المجموعة، اضغط «أصبح مختبِراً»، أبقِ التطبيق 14 يوماً): {TESTERS_PAGE}
  • قاعدة: ادعُ القارئ في الخاتمة إلى أن يصبح مختبِراً مجاناً عبر صفحة «كن مختبراً»، واذكر أن التجربة مجانية"""
                if product.get("app_store"):
                    facts += f"""
  • رابط التطبيق في متجر Google Play: {product['app_store']}"""
            name_rule = f"اسم المنتج {short_name(product)} يجب أن يظهر في العنوان"
        else:
            facts = "روابط منتجات DONIA LABS TECH:\n" + "\n".join(f"  • {n}: {u}" for n, u in PRODUCT_LINKS.items())
            name_rule = "اذكر اسم المنتج في العنوان"
        return f"""أنت كاتب محتوى تقني لشركة DONIA LABS TECH الجزائرية الناشئة.
اكتب مقالاً مفيداً وتسويقياً حول: "{topic}"
تاريخ اليوم: {date_str}

{facts}

القواعد الإلزامية:
- ابدأ بمشكلة حقيقية يعيشها الجمهور المستهدف، ثم اشرح كيف يحلّها المنتج
- لا تذكر أي ميزة أو سعر أو رقم أو عدد مستخدمين أو شهادة غير موجودة في البيانات أعلاه. إن احتجت مثالاً فاجعله مثالاً افتراضياً واضحاً ("تخيّل أن...")
- {name_rule}
- ضع رابط صفحة المنتج على موقعنا مرة واحدة على الأقل داخل النص، وفي الخاتمة دعوة للتجربة مع رابط المنتج (إن وُجد)
- لا تضع أي رابط آخر غير الروابط المذكورة أعلاه
- أسلوب مباشر وحماسي لكن احترافي — محتوى مفيد وليس إعلاناً
- لا تبدأ بـ "في عصر..." أو عبارات مبهمة

أعد الإجابة بهذا الشكل فقط (بدون أي نص إضافي):

عنوان: <عنوان جذاب يذكر اسم المنتج>
ملخص: <جملتان تُغريان بالقراءة وتذكران الفائدة الرئيسية>
وسوم: <3 وسوم مفصولة بفاصلة تشمل اسم المنتج>
---
<محتوى Markdown: يبدأ بـ ## (لا #)، 4 أقسام، 600-800 كلمة، يختتم برابط المنتج>"""

    area_context = {
        "marketing":       "التسويق الرقمي وبناء المجتمعات",
        "tech":            "بناء المنصات والتكنولوجيا",
        "entrepreneurship":"ريادة الأعمال الرقمية والذكاء الاصطناعي",
    }.get(area, "الذكاء الاصطناعي والمحتوى الرقمي")

    return f"""أنت كاتب متخصص في {area_context} لمختبر DONIA LABS TECH الرقمي.
اكتب مقالاً احترافياً عملياً حول: "{topic}"
تاريخ اليوم: {date_str}

القواعد الإلزامية:
- أسلوب مباشر وعملي كأنك تتحدث لرائد أعمال يبحث عن حلول
- لا تبدأ بـ "في عصر..." أو "في عالمنا اليوم..."
- مثال عملي أو رقم أو حالة واقعية في كل قسم
- اذكر DONIA LABS TECH بشكل طبيعي مرة أو مرتين فقط
- الخاتمة: دعوة للتواصل عبر https://wa.me/213674661737

أعد الإجابة بهذا الشكل فقط (بدون أي نص إضافي):

عنوان: <عنوان جذاب ومباشر>
ملخص: <جملتان تُغريان بالقراءة>
وسوم: <3 وسوم مفصولة بفاصلة>
---
<محتوى Markdown: يبدأ بـ ## (لا #)، 4 أقسام، 600-800 كلمة>"""

def call_deepseek(prompt):
    body = json.dumps({
        "model": "deepseek-chat",
        "max_tokens": 2500,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions", data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + os.environ["DEEPSEEK_API_KEY"].strip()},
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]

def parse(text, fallback_topic):
    sep = re.search(r"^---$", text, re.MULTILINE)
    if not sep:
        return {"title": fallback_topic, "excerpt": "", "tags": [], "markdown": text.strip()}
    header, body = text[:sep.start()], text[sep.end():].strip()
    tm = re.search(r"^عنوان:\s*(.+)$", header, re.M)
    em = re.search(r"^ملخص:\s*(.+)$",  header, re.M)
    km = re.search(r"^وسوم:\s*(.+)$",  header, re.M)
    return {
        "title":    tm.group(1).strip() if tm else fallback_topic,
        "excerpt":  em.group(1).strip() if em else "",
        "tags":     [t.strip() for t in re.split(r"[,،]", km.group(1)) if t.strip()] if km else [],
        "markdown": body,
    }

def md_to_html(md):
    h = md
    h = re.sub(r"^### (.+)$", r"<h4>\1</h4>",  h, flags=re.M)
    h = re.sub(r"^## (.+)$",  r"<h3>\1</h3>",  h, flags=re.M)
    h = re.sub(r"^# (.+)$",   r"<h2>\1</h2>",  h, flags=re.M)
    h = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", h)
    h = re.sub(r"\*(.+?)\*",     r"<em>\1</em>", h)
    h = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', h)
    h = re.sub(r"^\d+\.\s+(.+)$", r'<li data-ol="1">\1</li>', h, flags=re.M)
    h = re.sub(r"^-\s+(.+)$",     r'<li data-ol="0">\1</li>', h, flags=re.M)
    h = re.sub(r"^---$", r"<hr>", h, flags=re.M)
    lines, out, tag, para = h.split("\n"), [], None, []
    li_re = re.compile(r'^<li data-ol="(\d)">')
    def fp():
        if para:
            t = " ".join(para).strip()
            if t: out.append(f"<p>{t}</p>")
            para.clear()
    def cl():
        nonlocal tag
        if tag: out.append(f"</{tag}>"); tag = None
    for ln in lines:
        s = ln.strip()
        m = li_re.match(s)
        if m:
            fp(); want = "ol" if m.group(1)=="1" else "ul"
            if tag != want: cl(); out.append(f"<{want}>"); tag = want
            out.append(re.sub(r' data-ol="\d"', "", s))
        else:
            cl()
            if s.startswith("<h") or s.startswith("<hr"): fp(); out.append(s)
            elif s == "": fp()
            else: para.append(s)
    cl(); fp()
    return "\n".join(out)

# ─── روابط العمولة الذكية + اقتراح منتج DONIA ────────────────────────────────
def _plain(html_text):
    return re.sub(r"<[^>]+>", " ", html_text)

def _kw_hits(kw, text):
    if re.search(r"[A-Za-z]", kw):
        return len(re.findall(r"(?<![A-Za-z])" + re.escape(kw) + r"(?![A-Za-z])", text, re.I))
    return text.count(kw)

def _link_first(body_html, keywords, href, rel):
    """يضع الرابط على أول ذكر للكلمة داخل فقرة <p> (ليس في عنوان ولا داخل رابط آخر)."""
    for kw in sorted(keywords, key=len, reverse=True):
        pat = (r"(?<![A-Za-z])(" + re.escape(kw) + r")(?![A-Za-z])") if re.search(r"[A-Za-z]", kw) else "(" + re.escape(kw) + ")"
        for pm in re.finditer(r"<p>(.*?)</p>", body_html, re.S):
            para = pm.group(1)
            parts = re.split(r"(<a\b.*?</a>|<[^>]+>)", para, flags=re.S)
            for i, part in enumerate(parts):
                if part.startswith("<"):
                    continue
                m = re.search(pat, part, re.I)
                if m:
                    parts[i] = part[:m.start()] + f'<a href="{href}" target="_blank" rel="{rel}">{m.group(1)}</a>' + part[m.end():]
                    new_para = "".join(parts)
                    return body_html[:pm.start(1)] + new_para + body_html[pm.end(1):], True
    return body_html, False

def apply_affiliates(body_html, p):
    """يختار عرضاً أو عرضين مناسبين فقط حسب الكلمات المفتاحية، ويضيف صندوقاً وسطر إفصاح."""
    offers = [o for o in AFFILIATES.get("offers", []) if o.get("enabled") and (o.get("url") or "").startswith("https://")]
    if not offers:
        return body_html, []
    text = " ".join([p["title"], " ".join(p["tags"]), _plain(body_html)])
    scored = []
    for o in offers:
        score = sum(_kw_hits(k, text) for k in o.get("keywords", []))
        if score > 0:
            scored.append((score, o))
    scored.sort(key=lambda x: -x[0])
    chosen = [o for _, o in scored[: int(AFFILIATES.get("max_per_article", 2))]]
    if not chosen:
        return body_html, []
    items = []
    for o in chosen:
        rel = "sponsored nofollow noopener" if o.get("sponsored", True) else "noopener"
        if o.get("inline", True):
            body_html, _ = _link_first(body_html, o.get("keywords", []), o["url"], rel)
        items.append(f'<li><a href="{o["url"]}" target="_blank" rel="{rel}"><strong>{o["name"]}</strong></a> — {o.get("pitch", "")}</li>')
    box = '<aside class="aff"><h4>🔗 أدوات ذكرناها في المقال</h4><ul>' + "".join(items) + "</ul>"
    if any(o.get("sponsored", True) for o in chosen):
        box += f'<p class="disc">{AFFILIATES.get("disclosure", "")}</p>'
    box += "</aside>"
    return body_html + "\n" + box, [o["id"] for o in chosen]

def product_box(p, area, product):
    """صندوق «من منتجات DONIA» — للمقال عن منتج: رابط صفحته، ولغيره: أنسب منتج حسب الكلمات."""
    if area == "products" and product:
        best = product
    else:
        text = " ".join([p["title"], " ".join(p["tags"]), p["markdown"]])
        scored = sorted(((sum(_kw_hits(k, text) for k in x.get("keywords", [])), x) for x in LIVE_PRODUCTS),
                        key=lambda t: -t[0])
        if not scored or scored[0][0] < 2:
            return ""
        best = scored[0][1]
    cta = f'<a class="pbtn" href="{product_page(best)}">اكتشف {short_name(best)}</a>'
    return (f'<aside class="dprod"><span>من منتجات DONIA LABS TECH</span><h4>{best["name"]["ar"]}</h4>'
            f'<p>{best["desc"]["ar"]}</p>{cta}</aside>')

def build_html_page(p, area, now, image, product=None):
    canonical = f"{SITE_URL}/blog/{now.strftime('%Y-%m-%d')}.html"
    esc = lambda s: str(s).replace('"','&quot;').replace('<','&lt;').replace('>','&gt;')
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "BlogPosting",
        "headline": p["title"], "description": p["excerpt"],
        "image": image, "datePublished": now.replace(tzinfo=timezone.utc).isoformat(),
        "author": {"@type":"Person","name":AUTHOR_NAME,"jobTitle":AUTHOR_TITLE,"url":SITE_URL},
        "publisher": {"@type":"Organization","name":"DONIA LABS TECH",
                      "logo":{"@type":"ImageObject","url":f"{SITE_URL}/images/daoud-touina.jpg"}},
        "mainEntityOfPage": {"@type":"WebPage","@id":canonical},
        "url": canonical, "keywords": ", ".join(p["tags"]), "inLanguage": "ar",
    }, ensure_ascii=False, indent=2)
    body_html = md_to_html(p["markdown"])
    body_html, _aff = apply_affiliates(body_html, p)
    body_html += product_box(p, area, product)
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com; font-src 'self' data: https://fonts.gstatic.com https://cdnjs.cloudflare.com; img-src 'self' data: blob: https:; media-src 'self' data: blob:; connect-src 'self' https://donia-site-chat.daoud1touina.workers.dev https://formspree.io https://cloudflareinsights.com; frame-src 'self' https://www.youtube.com https://www.youtube-nocookie.com; worker-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'self' https://formspree.io; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{esc(p['title'])} | DONIA LABS TECH</title>
<meta name="description" content="{esc(p['excerpt'][:160])}">
<meta name="author" content="{AUTHOR_NAME}">
<meta property="og:type"        content="article">
<meta property="og:title"       content="{esc(p['title'])}">
<meta property="og:description" content="{esc(p['excerpt'][:160])}">
<meta property="og:image"       content="{image}">
<meta property="og:url"         content="{canonical}">
<meta property="og:site_name"   content="DONIA LABS TECH">
<meta name="twitter:card"       content="summary_large_image">
<meta name="twitter:title"      content="{esc(p['title'])}">
<meta name="twitter:description" content="{esc(p['excerpt'][:160])}">
<meta name="twitter:image"      content="{image}">
<link rel="canonical" href="{canonical}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700;800&display=swap" rel="stylesheet">
<script type="application/ld+json">
{jsonld}
</script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:'Tajawal',sans-serif;background:#f8fafc;color:#1e293b;line-height:1.85;direction:rtl}}
header{{background:linear-gradient(135deg,#0f172a,#1a0a3a);padding:40px 20px 30px;text-align:center}}
header a{{color:#c4b5fd;font-size:.85rem;text-decoration:none;display:inline-flex;align-items:center;gap:6px;margin-bottom:18px}}
header h1{{color:#fff;font-size:clamp(1.5rem,4vw,2.1rem);font-weight:800;line-height:1.25;margin-bottom:12px}}
.meta{{color:#94a3b8;font-size:.82rem;display:flex;flex-wrap:wrap;gap:12px;justify-content:center}}
.hero-img{{width:100%;max-height:380px;object-fit:cover;display:block}}
.container{{max-width:760px;margin:0 auto;padding:36px 20px 60px}}
h2{{font-size:1.5rem;color:#7c3aed;margin:2rem 0 .8rem;font-weight:800}}
h3{{font-size:1.2rem;color:#06b6d4;margin:1.5rem 0 .6rem;font-weight:700}}
h4{{font-size:1.05rem;color:#1e293b;margin:1.2rem 0 .5rem;font-weight:700}}
p{{margin-bottom:1rem}}
ul,ol{{padding-right:1.2rem;margin-bottom:1rem}}
li{{padding:3px 0}}
strong{{color:#0f172a}}
a{{color:#7c3aed;text-decoration:none;border-bottom:1px dashed #7c3aed}}
hr{{border:none;border-top:2px solid #e2e8f0;margin:2rem 0}}
.tags{{display:flex;flex-wrap:wrap;gap:8px;margin:2rem 0 0}}
.tag{{background:#ede9fe;color:#7c3aed;padding:4px 14px;border-radius:20px;font-size:.8rem;font-weight:700}}
footer{{text-align:center;padding:24px;font-size:.8rem;color:#64748b;border-top:1px solid #e2e8f0}}
.aff{{background:#f0f9ff;border:1px solid #bae6fd;border-radius:14px;padding:16px 18px;margin:2rem 0}}
.aff h4{{margin:0 0 .5rem;color:#0b2150}}
.aff .disc{{font-size:.78rem;color:#64748b;margin:.6rem 0 0}}
.dprod{{background:linear-gradient(135deg,#071634,#12306e);color:#e9eefb;border-radius:18px;padding:20px;margin:2rem 0;border:1px solid rgba(233,185,73,.35)}}
.dprod span{{color:#f7dc8a;font-size:.8rem;font-weight:700}}
.dprod h4{{color:#fff;margin:.3rem 0}}
.dprod p{{color:#a7b6d8;font-size:.92rem}}
.dprod .pbtn{{display:inline-block;background:linear-gradient(90deg,#e9b949,#f7dc8a);color:#071634;border:0;border-radius:999px;padding:8px 20px;font-weight:800;margin-top:.4rem}}
</style>
</head>
<body>
<header>
  <a href="{SITE_URL}">← العودة إلى DONIA LABS TECH</a>
  <h1>{esc(p['title'])}</h1>
  <div class="meta">
    <span>✍ {AUTHOR_NAME}</span>
    <span>📅 {now.strftime('%Y-%m-%d')}</span>
    <span>⏱ {max(1,round(len(p['markdown'].split())//180))} دقائق</span>
  </div>
</header>
<img src="{image}" alt="{esc(p['title'])}" class="hero-img">
<div class="container">
{body_html}
<div class="tags">{''.join(f'<span class="tag">{esc(t)}</span>' for t in p["tags"])}</div>
</div>
<footer>© 2026 DONIA LABS TECH — <a href="{SITE_URL}">donialabstech.online</a></footer>
<script src="/greetings/donia-greetings.js" data-site="company" data-donia-greet defer></script>
</body>
</html>"""

def main():
    now = datetime.now(timezone.utc)
    date_str = f"{AR_DAYS[now.weekday()]}، {now.day} {AR_MONTHS[now.month]} {now.year}"

    # Load existing titles for dedup check
    manifest_path = os.path.join(BLOG_DIR, "index.json")
    existing_titles = set()
    if os.path.exists(manifest_path):
        with open(manifest_path, encoding="utf-8") as f:
            existing_titles = {a.get("title","") for a in json.load(f).get("articles",[])}

    area, topic, product = pick_area_and_topic(existing_titles, now)
    print(f"🧭 Area: {area} | Topic: {topic} | Product: {short_name(product) if product else '-'}")

    # Guard against overwriting an already-published article for today when
    # the workflow is re-run manually the same day (e.g. for testing).
    fname = now.strftime("%Y-%m-%d") + ".html"
    path  = os.path.join(BLOG_DIR, fname)
    force_overwrite = os.environ.get("FORCE_OVERWRITE", "").strip().lower() == "true"
    if os.path.exists(path) and not force_overwrite:
        print(f"::warning::Article {fname} already exists — skipping to avoid overwriting "
              f"today's published article. Set force_overwrite=true to replace it intentionally.")
        gho = os.environ.get("GITHUB_OUTPUT")
        if gho:
            with open(gho, "a", encoding="utf-8") as f:
                f.write("skipped=true\n")
        return

    try:
        raw = call_deepseek(build_prompt(topic, area, date_str, product))
    except urllib.error.HTTPError as e:
        print(f"::error::DeepSeek API {e.code}: {e.read().decode('utf-8','ignore')}", file=sys.stderr)
        sys.exit(1)

    p     = parse(raw, topic)
    image = IMAGE_POOL.get(area, IMAGE_POOL["ai_earn"])
    html  = build_html_page(p, area, now, image, product)

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Published: {fname} | Area: {area} | Title: {p['title']}")

    # Expose for GitHub Actions commit message
    gho = os.environ.get("GITHUB_OUTPUT")
    if gho:
        with open(gho, "a", encoding="utf-8") as f:
            f.write(f"article_title={p['title']}\n")
            f.write(f"article_area={area}\n")

if __name__ == "__main__":
    main()
