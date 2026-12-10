from engine import rsbi, sbt, screen

ok = dict(cause_ok=True, effort=True, stable=True, awake=True, fio2=40, peep=5, spo2=95)
assert screen(**ok)["ready"]
for change in (dict(fio2=60), dict(peep=10), dict(spo2=85), dict(stable=False), dict(ph=7.2), dict(pao2=50)):
    assert not screen(**{**ok, **change})["ready"], change
assert rsbi(20, 400) == 50
good = dict(minutes=30, rr=22, spo2=95, hr=90, base_hr=85, sbp=125, distress=False)
assert sbt(**good)["status"] == "passed"
assert sbt(**{**good, "minutes": 10})["status"] == "continue"
for change in (dict(rr=38), dict(spo2=86), dict(hr=110), dict(sbp=190), dict(distress=True)):
    assert sbt(**{**good, **change})["status"] == "stop", change
print("ALL PASSED")
