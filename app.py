import streamlit as st
from engine import rsbi, sbt, screen

st.set_page_config(page_title="VentReady", page_icon="assets/logo.png", layout="centered")
def reset():
    for k in ("show1", "show2", "case1", "case2"):
        st.session_state.pop(k, None)
AR = st.radio("lang", ["العربية", "English"], horizontal=True, label_visibility="collapsed", on_change=reset) == "العربية"
def t(ar, en): return ar if AR else en

d = "rtl" if AR else "ltr"
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;800&display=swap');
.stApp p,.stApp label,.stApp h1,.stApp h3,.stApp li,.stApp button{{font-family:Tajawal,sans-serif}}
.block-container{{direction:{d};max-width:760px}}
[data-testid="stNumberInput"] input{{direction:ltr}}
.hero{{display:flex;gap:1rem;align-items:center;border-bottom:3px solid #26306B;padding-bottom:.9rem;margin-bottom:1rem}}
.hero svg{{width:58px;height:58px;flex:none}} .hero h1{{color:#26306B;margin:0;padding:0;font-weight:800;font-size:1.8rem}} .hero p{{color:#515879;margin:0}}
.verdict{{display:flex;gap:1rem;align-items:center;flex-wrap:wrap;background:linear-gradient(135deg,var(--c),var(--c2));border-radius:20px;padding:1.3rem 1.4rem;margin:1.2rem 0 .8rem;box-shadow:0 14px 30px -16px var(--c)}}
.verdict,.grid,.box{{font-family:Tajawal,sans-serif}} .verdict *{{color:#fff}} .verdict .txt{{flex:1;min-width:200px}} .verdict b{{display:block;font:800 1.45rem/1.4 Tajawal,sans-serif}} .verdict small{{font-size:.95rem;opacity:.92}}
.ring{{width:92px;height:92px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(#fff calc(var(--p)*1%),rgba(255,255,255,.25) 0)}}
.ring span{{width:72px;height:72px;border-radius:50%;background:var(--c);display:grid;place-items:center;font-weight:800;font-size:1.25rem;direction:ltr}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:.7rem;margin-bottom:.9rem}}
.card{{background:var(--bg);border:1px solid var(--k);border-top:5px solid var(--k);border-radius:14px;padding:.7rem .85rem;color:#161B3D}}
.card .h{{display:flex;justify-content:space-between;gap:.4rem;font-size:.88rem;color:#515879}}
.card .i{{width:22px;height:22px;flex:none;border-radius:50%;background:var(--k);color:#fff;display:grid;place-items:center;font-size:.8rem}}
.card .v{{font-size:1.55rem;font-weight:800;color:var(--k)}} .card .n{{font-size:.76rem;color:#515879}}
.gauge{{direction:ltr;position:relative;height:12px;border-radius:9px;margin:.7rem 0 .3rem;background:linear-gradient(90deg,#12A877 0 52.5%,#E0527A 52.5%)}}
.gauge i{{position:absolute;top:-5px;width:6px;height:22px;margin-left:-3px;background:#161B3D;border:1px solid #fff;border-radius:4px}}
.box{{background:#fff;border-radius:14px;padding:.9rem 1.1rem;margin-bottom:.9rem;color:#161B3D;box-shadow:0 4px 18px -10px #26306B}}
</style>
<div class="hero"><svg viewBox="0 0 64 64" fill="none" stroke="#26306B" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
<path d="M32 6V28L24 36M32 28L40 36"/><path d="M25 17C14 19 7 36 7 50C7 58 13 59 19 56C25 54 27 50 27 44V24"/><path d="M39 17C50 19 57 36 57 50C57 58 51 59 45 56C39 54 37 50 37 44V24"/></svg>
<div><h1>VentReady</h1><p>{t("مساعد فطام المريض البالغ من جهاز التنفس الصناعي","Ventilator weaning assistant for adults")}</p></div></div>""", unsafe_allow_html=True)

LOOK = {"good": ("#08785A", "#12A877"), "wait": ("#A85B00", "#D98A0B"), "bad": ("#A8204A", "#DC4A6C")}

def html(x):
    st.html(x)

def verdict(kind, title, sub, percent, center):
    c, c2 = LOOK[kind]
    html(f'<div class="verdict" style="--c:{c};--c2:{c2}"><div class="ring" style="--p:{percent:.0f}"><span>{center}</span></div>'
         f'<div class="txt"><b>{title}</b><small>{sub}</small></div></div>')

def cards(items):
    out = ""
    for name, value, note, ok in items:
        k, bg, icon = ("#08785A", "#EFFAF6", "✓") if ok else ("#BC2B54", "#FFF0F4", "✕")
        out += (f'<div class="card" style="--k:{k};--bg:{bg}"><div class="h"><span>{name}</span><span class="i">{icon}</span></div>'
                f'<div class="v"><bdi>{value}</bdi></div><div class="n"><bdi>{note}</bdi></div></div>')
    html(f'<div class="grid">{out}</div>')

def num(col, key, label, lo, hi, step=1.0):
    return col.number_input(label, lo, hi, value=None, step=step, key=key)

K1 = ["cause", "effort", "stable", "awake", "fio2", "peep", "spo2", "pao2", "ph"]
C1 = [("مريض جاهز","Ready patient",[True,True,True,True,40,5,96,90,7.40]),
      ("احتياج أكسجين و PEEP عالي","High FiO₂ and PEEP",[False,True,True,True,70,12,91,80,7.36]),
      ("دورة دموية غير مستقرة","Hemodynamically unstable",[True,True,False,True,40,6,94,85,7.32]),
      ("تحت تهدئة عميقة","Deeply sedated",[True,False,True,False,35,5,97,100,7.41]),
      ("حموضة شديدة","Severe acidemia",[True,True,True,True,45,8,92,72,7.19])]
K2 = ["mins", "rr", "s2", "sbp", "base", "hr", "vt", "distress"]
C2 = [("تجربة ناجحة","Successful trial",[30,20,96,125,85,92,420,False]),
      ("لسه في أول التجربة","Early in the trial",[10,24,95,130,88,95,380,False]),
      ("تنفس سريع وسطحي","Rapid shallow breathing",[15,40,92,140,90,105,220,True]),
      ("هبوط الأكسجين","Desaturation",[20,28,85,135,86,100,350,False]),
      ("ضغط ونبض مرتفعين","High BP and heart rate",[25,30,93,190,90,125,360,False])]

def load(box, keys, cases, show):
    i = st.session_state[box]
    for n, k in enumerate(keys):
        v = None if i is None else cases[i][2][n]
        if k in ("cause", "effort", "stable", "awake", "distress"):
            st.session_state[k] = bool(v)
        else:
            st.session_state[k] = None if v is None else float(v)
    st.session_state[show] = i is not None

def picker(box, keys, cases, show):
    st.selectbox(t("حالة جاهزة للعرض","Demo case"), [None, *range(len(cases))], key=box,
                 format_func=lambda i: t("إدخال يدوي","Manual entry") if i is None else t(*cases[i][:2]),
                 on_change=load, args=(box, keys, cases, show))

tab1, tab2, tab3 = st.tabs([t("١. هل هو جاهز؟","1. Ready?"), t("٢. أثناء التجربة","2. During the trial"), t("عن الأداة","About")])

with tab1:
    picker("case1", K1, C1, "show1")
    with st.form("screen"):
        st.write(t("علّم على ما ينطبق على المريض:","Tick what applies to the patient:"))
        cause = st.checkbox(t("سبب الفشل التنفسي اتحسن","Cause of respiratory failure is improving"), key="cause")
        effort = st.checkbox(t("بيبدأ النفس من نفسه","Can start spontaneous breaths"), key="effort")
        stable = st.checkbox(t("الدورة الدموية مستقرة (بدون أو بجرعة قليلة من رافعات الضغط)","Hemodynamically stable (no or low-dose vasopressors)"), key="stable")
        awake = st.checkbox(t("التهدئة قليلة ومستوى الوعي مقبول","Minimal sedation, acceptable consciousness"), key="awake")
        a, b = st.columns(2)
        fio2 = num(a, "fio2", "FiO₂ (%)", 21.0, 100.0)
        peep = num(b, "peep", "PEEP (cmH₂O)", 0.0, 30.0)
        spo2 = num(a, "spo2", "SpO₂ (%)", 50.0, 100.0)
        pao2 = num(b, "pao2", t("PaO₂ (اختياري)","PaO₂ (optional)"), 20.0, 600.0)
        ph = num(a, "ph", t("pH (اختياري)","pH (optional)"), 6.8, 7.8, 0.01)
        go = st.form_submit_button(t("افحص الجاهزية","Check readiness"), type="primary")
    if go or st.session_state.get("show1"):
        if None in (fio2, peep, spo2):
            st.error(t("اكتب FiO₂ و PEEP و SpO₂.","Enter FiO₂, PEEP and SpO₂."))
        else:
            r = screen(cause, effort, stable, awake, fio2, peep, spo2, pao2, ph)
            c = r["checks"]
            met, total = sum(c.values()), len(c)
            if r["ready"]:
                verdict("good", t("جاهز لتجربة التنفس التلقائي (SBT)","Ready for a spontaneous breathing trial (SBT)"),
                        t("ابدأ التجربة وراقب المريض من 30 إلى 120 دقيقة","Start the trial and monitor for 30–120 minutes"), 100, f"{met}/{total}")
            else:
                verdict("bad", t("غير جاهز حاليًا","Not ready yet"),
                        t("عالج البنود الحمراء وأعد الفحص","Address the red items and re-screen"), 100 * met / total, f"{met}/{total}")
            def yn(k): return t("متحقق","Met") if c[k] else t("غير متحقق","Not met")
            items = [(t("سبب الفشل التنفسي","Cause of failure"), yn("cause"), t("لازم يكون بيتحسن","Must be improving"), c["cause"]),
                     (t("الجهد التنفسي","Breathing effort"), yn("effort"), t("يبدأ النفس من نفسه","Spontaneous breaths"), c["effort"]),
                     (t("الدورة الدموية","Hemodynamics"), yn("stable"), t("مستقرة","Stable"), c["stable"]),
                     (t("الوعي والتهدئة","Sedation"), yn("awake"), t("تهدئة قليلة","Minimal sedation"), c["awake"]),
                     ("FiO₂", f"{fio2:.0f}%", "≤ 50%", c["fio2"]),
                     ("PEEP", f"{peep:.0f}", "≤ 8 cmH₂O", c["peep"]),
                     ("SpO₂", f"{spo2:.0f}%", "≥ 90%" + (f" · P/F {r['pf']:.0f} (≥ 150)" if r["pf"] else ""), c["oxy"])]
            if "ph" in c:
                items.append(("pH", f"{ph:.2f}", "≥ 7.25", c["ph"]))
            cards(items)

with tab2:
    st.caption(t("استخدمها فقط بعد ما المريض ينجح في الفحص الأول.","Use only after the patient passes the screen."))
    picker("case2", K2, C2, "show2")
    with st.form("sbt"):
        a, b = st.columns(2)
        mins = num(a, "mins", t("مدة التجربة (دقيقة)","Minutes elapsed"), 0.0, 180.0)
        rr = num(b, "rr", t("معدل التنفس","Respiratory rate"), 4.0, 80.0)
        s2 = num(a, "s2", "SpO₂ (%) ", 50.0, 100.0)
        sbp = num(b, "sbp", t("الضغط الانقباضي","Systolic BP"), 40.0, 260.0)
        base = num(a, "base", t("النبض قبل التجربة","Baseline heart rate"), 30.0, 220.0)
        hr = num(b, "hr", t("النبض الآن","Heart rate now"), 30.0, 220.0)
        vt = num(a, "vt", t("Tidal volume بالمل (اختياري)","Tidal volume, mL (optional)"), 50.0, 1500.0, 10.0)
        distress = st.checkbox(t("إجهاد تنفسي: عرق، هياج، أو استخدام العضلات المساعدة","Distress: sweating, agitation or accessory muscle use"), key="distress")
        go2 = st.form_submit_button(t("قيّم التجربة","Assess trial"), type="primary")
    if go2 or st.session_state.get("show2"):
        if None in (mins, rr, s2, sbp, base, hr):
            st.error(t("اكتب كل القيم المطلوبة.","Enter all required values."))
        else:
            r = sbt(mins, rr, s2, hr, base, sbp, distress)
            pct, clock = min(100, 100 * mins / 30), f"{mins:.0f}′"
            if r["status"] == "stop":
                verdict("bad", t("أوقف التجربة","Stop the trial"), t("ارجع للدعم السابق وبلّغ الطبيب","Restore support and inform the physician"), pct, clock)
            elif r["status"] == "continue":
                verdict("wait", t("كمّل المتابعة","Keep monitoring"), t("لسه ما وصلتش 30 دقيقة","Under 30 minutes so far"), pct, clock)
            else:
                verdict("good", t("نجح في التجربة","Trial passed"), t("قيّم إمكانية نزع الأنبوبة","Assess for extubation"), 100, clock)
            f = r["failed"]
            cards([(t("معدل التنفس","Respiratory rate"), f"{rr:.0f}", "≤ 35 / min", "rr" not in f),
                   ("SpO₂", f"{s2:.0f}%", "≥ 90%", "spo2" not in f),
                   (t("النبض","Heart rate"), f"{hr:.0f}", t(f"قبل التجربة {base:.0f}، الحد 140 أو تغير 20%", f"Baseline {base:.0f}; limit 140 or 20% change"), "hr" not in f),
                   (t("الضغط الانقباضي","Systolic BP"), f"{sbp:.0f}", "90–180 mmHg", "bp" not in f),
                   (t("علامات الإجهاد","Distress"), t("موجودة","Present") if distress else t("لا توجد","None"), t("عرق، هياج، عضلات مساعدة","Sweating, agitation, accessory muscles"), not distress)])
            if r["status"] == "passed":
                html('<div class="box"><b>' + t("قبل نزع الأنبوبة تأكد من:","Before extubation, check:") + '</b><br>' +
                     t("حماية مجرى الهواء، قوة الكحة، كمية الإفرازات، واختبار تسرب الكاف للمعرضين للخطر.","Airway protection, cough strength, secretions, and a cuff-leak test if at risk.") + '</div>')
            if vt:
                v = rsbi(rr, vt)
                html(f'<div class="box"><b>RSBI: <bdi>{v:.0f}</bdi></b><div class="gauge"><i style="left:{min(v, 200) / 2:.1f}%"></i></div>'
                     '<small>' + t("الخط الفاصل 105. مؤشر مساعد فقط ولا يحدد القرار وحده.","Cut-off 105. Supporting sign only; it does not decide on its own.") + '</small></div>')

with tab3:
    st.write(t("نظام خبير مبني على قواعد: فحص يومي للجاهزية ثم متابعة تجربة التنفس التلقائي (30–120 دقيقة). الحدود المستخدمة شائعة وقد تختلف حسب بروتوكول المستشفى.",
               "A rule-based expert system: a daily readiness screen, then monitoring of the spontaneous breathing trial (30–120 minutes). Thresholds are common ones and vary between hospital protocols."))
    st.write(t("حسب إرشادات AARC 2024، حساب RSBI غير ضروري لتحديد الجاهزية، لذلك يظهر كمعلومة مساعدة فقط.",
               "The AARC 2024 guideline suggests RSBI is not needed to determine SBT readiness, so it is shown as supporting information only."))

st.warning(t("أداة تعليمية، وليست بديلًا عن تقييم الطبيب وأخصائي الرعاية التنفسية.","Educational tool, not a substitute for clinical judgment."))
