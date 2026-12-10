import streamlit as st
from engine import rsbi, sbt, screen

st.set_page_config(page_title="VentReady", page_icon="🌬️", layout="centered")
AR = st.radio("lang", ["العربية", "English"], horizontal=True, label_visibility="collapsed") == "العربية"
def t(ar, en): return ar if AR else en

d = "rtl" if AR else "ltr"
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;800&display=swap');
.stApp p,.stApp label,.stApp h1,.stApp h3,.stApp li,.stApp button{{font-family:Tajawal,sans-serif}}
.block-container{{direction:{d};max-width:760px}}
[data-testid="stNumberInput"] input{{direction:ltr}}
.hero{{background:#26306B;border-radius:22px 22px 4px 4px;padding:1.4rem 1.6rem 0;margin-bottom:1rem}}
.hero h1{{color:#fff;margin:0;padding:0;font-weight:800}} .hero p{{color:#C9CEF5}} .hero svg{{width:100%;height:56px;display:block}}
.res{{border-inline-start:10px solid var(--c);background:#fff;padding:1rem 1.2rem;margin:.8rem 0;font-size:1.3rem;font-weight:800;color:var(--c)}}
</style>
<div class="hero"><h1>VentReady 🌬️</h1><p>{t("مساعد فطام المريض البالغ من جهاز التنفس الصناعي","Ventilator weaning assistant for adults")}</p>
<svg viewBox="0 0 700 56" preserveAspectRatio="none" fill="none" stroke="#7EE0C3" stroke-width="3">
<path d="M0 46H60L70 8H130C140 40 160 46 200 46H260L270 8H330C340 40 360 46 400 46H460L470 8H530C540 40 560 46 600 46H700"/></svg></div>""", unsafe_allow_html=True)

def result(text, color):
    st.markdown(f'<div class="res" style="--c:{color}">{text}</div>', unsafe_allow_html=True)

GREEN, AMBER, RED = "#167D5B", "#A86400", "#B3261E"

def num(col, label, lo, hi, step=1.0):
    return col.number_input(label, lo, hi, value=None, step=step)

tab1, tab2, tab3 = st.tabs([t("١. هل هو جاهز؟","1. Ready?"), t("٢. أثناء التجربة","2. During the trial"), t("عن الأداة","About")])

with tab1:
    with st.form("screen"):
        st.write(t("علّم على ما ينطبق على المريض:","Tick what applies to the patient:"))
        cause = st.checkbox(t("سبب الفشل التنفسي اتحسن","Cause of respiratory failure is improving"))
        effort = st.checkbox(t("بيبدأ النفس من نفسه","Can start spontaneous breaths"))
        stable = st.checkbox(t("الدورة الدموية مستقرة (بدون أو بجرعة قليلة من رافعات الضغط)","Hemodynamically stable (no or low-dose vasopressors)"))
        awake = st.checkbox(t("التهدئة قليلة ومستوى الوعي مقبول","Minimal sedation, acceptable consciousness"))
        a, b = st.columns(2)
        fio2 = num(a, "FiO₂ (%)", 21.0, 100.0)
        peep = num(b, "PEEP (cmH₂O)", 0.0, 30.0)
        spo2 = num(a, "SpO₂ (%)", 50.0, 100.0)
        pao2 = num(b, t("PaO₂ (اختياري)","PaO₂ (optional)"), 20.0, 600.0)
        ph = num(a, t("pH (اختياري)","pH (optional)"), 6.8, 7.8, 0.01)
        go = st.form_submit_button(t("افحص الجاهزية","Check readiness"), type="primary")
    if go:
        if None in (fio2, peep, spo2):
            st.error(t("اكتب FiO₂ و PEEP و SpO₂.","Enter FiO₂, PEEP and SpO₂."))
        else:
            r = screen(cause, effort, stable, awake, fio2, peep, spo2, pao2, ph)
            names = {"cause":t("تحسن السبب","Cause improving"),"effort":t("جهد تنفسي ذاتي","Spontaneous effort"),
                     "stable":t("استقرار الدورة الدموية","Hemodynamic stability"),"awake":t("الوعي والتهدئة","Consciousness / sedation"),
                     "fio2":"FiO₂ ≤ 50%","peep":"PEEP ≤ 8","oxy":t("الأكسجة: SpO₂ ≥ 90 (و P/F ≥ 150 إن وجد)","Oxygenation: SpO₂ ≥ 90 (and P/F ≥ 150 if given)"),"ph":"pH ≥ 7.25"}
            if r["ready"]:
                result(t("جاهز لتجربة التنفس التلقائي (SBT)","Ready for a spontaneous breathing trial (SBT)"), GREEN)
            else:
                result(t("غير جاهز حاليًا، عالج النقاط ❌ وأعد الفحص","Not ready yet. Address the ❌ items and re-screen"), RED)
            for k, v in r["checks"].items():
                st.write(("✅ " if v else "❌ ") + names[k])
            if r["pf"]:
                st.write(f"PaO₂/FiO₂ = {r['pf']:.0f}")

with tab2:
    st.caption(t("استخدمها فقط بعد ما المريض ينجح في الفحص الأول.","Use only after the patient passes the screen."))
    with st.form("sbt"):
        a, b = st.columns(2)
        mins = num(a, t("مدة التجربة (دقيقة)","Minutes elapsed"), 0.0, 180.0)
        rr = num(b, t("معدل التنفس","Respiratory rate"), 4.0, 80.0)
        s2 = num(a, "SpO₂ (%) ", 50.0, 100.0)
        sbp = num(b, t("الضغط الانقباضي","Systolic BP"), 40.0, 260.0)
        base = num(a, t("النبض قبل التجربة","Baseline heart rate"), 30.0, 220.0)
        hr = num(b, t("النبض الآن","Heart rate now"), 30.0, 220.0)
        vt = num(a, t("Tidal volume بالمل (اختياري)","Tidal volume, mL (optional)"), 50.0, 1500.0, 10.0)
        distress = st.checkbox(t("إجهاد تنفسي: عرق، هياج، أو استخدام العضلات المساعدة","Distress: sweating, agitation or accessory muscle use"))
        go2 = st.form_submit_button(t("قيّم التجربة","Assess trial"), type="primary")
    if go2:
        if None in (mins, rr, s2, sbp, base, hr):
            st.error(t("اكتب كل القيم المطلوبة.","Enter all required values."))
        else:
            r = sbt(mins, rr, s2, hr, base, sbp, distress)
            why = {"rr":t("معدل التنفس أعلى من 35","Respiratory rate above 35"),"spo2":t("SpO₂ أقل من 90","SpO₂ below 90"),
                   "hr":t("النبض فوق 140 أو اتغير 20% أو أكتر","Heart rate above 140 or changed by 20%+"),
                   "bp":t("الضغط خارج 90–180","Systolic BP outside 90–180"),"distress":t("علامات إجهاد","Signs of distress")}
            if r["status"] == "stop":
                result(t("أوقف التجربة وارجع للدعم السابق وبلّغ الطبيب","Stop the trial, restore support and inform the physician"), RED)
                for k in r["failed"]:
                    st.write("❌ " + why[k])
            elif r["status"] == "continue":
                result(t("كمّل المتابعة، لسه ما وصلتش 30 دقيقة","Keep monitoring: under 30 minutes"), AMBER)
            else:
                result(t("نجح في التجربة، قيّم إمكانية نزع الأنبوبة","Trial passed. Assess for extubation"), GREEN)
                st.write(t("قبل النزع: حماية مجرى الهواء، قوة الكحة، كمية الإفرازات، واختبار تسرب الكاف للمعرضين للخطر.","Before extubation: airway protection, cough strength, secretions, and a cuff-leak test if at risk."))
            if vt:
                v = rsbi(rr, vt)
                st.metric("RSBI", f"{v:.0f}")
                st.caption(t("أقل من 105 مؤشر مساعد فقط، ولا يحدد القرار وحده.","Below 105 is a supporting sign only; it does not decide on its own."))

with tab3:
    st.write(t("نظام خبير مبني على قواعد: فحص يومي للجاهزية ثم متابعة تجربة التنفس التلقائي (30–120 دقيقة). الحدود المستخدمة شائعة وقد تختلف حسب بروتوكول المستشفى.",
               "A rule-based expert system: a daily readiness screen, then monitoring of the spontaneous breathing trial (30–120 minutes). Thresholds are common ones and vary between hospital protocols."))
    st.write(t("حسب إرشادات AARC 2024، حساب RSBI غير ضروري لتحديد الجاهزية، لذلك يظهر كمعلومة مساعدة فقط.",
               "The AARC 2024 guideline suggests RSBI is not needed to determine SBT readiness, so it is shown as supporting information only."))

st.warning(t("أداة تعليمية، وليست بديلًا عن تقييم الطبيب وأخصائي الرعاية التنفسية.","Educational tool, not a substitute for clinical judgment."))
