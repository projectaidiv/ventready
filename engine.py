"""نظام قواعد لفطام جهاز التنفس (للبالغين)."""

def screen(cause_ok, effort, stable, awake, fio2, peep, spo2, pao2=None, ph=None):
    """الفحص اليومي: هل المريض جاهز لتجربة التنفس التلقائي (SBT)؟"""
    pf = pao2 / (fio2 / 100) if pao2 is not None else None
    checks = {
        "cause": cause_ok, "effort": effort, "stable": stable, "awake": awake,
        "fio2": fio2 <= 50, "peep": peep <= 8,
        "oxy": spo2 >= 90 and (pf is None or pf >= 150),
    }
    if ph is not None:
        checks["ph"] = ph >= 7.25
    return {"ready": all(checks.values()), "checks": checks, "pf": pf}

def rsbi(rr, vt_ml):
    return rr / (vt_ml / 1000)

def sbt(minutes, rr, spo2, hr, base_hr, sbp, distress):
    """متابعة التجربة: stop / continue / passed."""
    signs = {
        "rr": rr > 35, "spo2": spo2 < 90,
        "hr": hr > 140 or abs(hr - base_hr) >= 0.2 * base_hr,
        "bp": sbp > 180 or sbp < 90, "distress": distress,
    }
    failed = [k for k, v in signs.items() if v]
    status = "stop" if failed else ("passed" if minutes >= 30 else "continue")
    return {"status": status, "failed": failed}
