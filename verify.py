"""Meaningful independent checks for the scientific model and exported data."""
import json
from dataclasses import replace
from pathlib import Path
import numpy as np
from core import Parameters, PRESETS, simulate, load_settings, settings_json, csv_data
from geometry import build_geometry, posed_vertices


def verify():
    checks=[]; maximum_error=0
    def check(ok,label):
        if not ok:raise AssertionError(label)
        checks.append(label)
    for label,p in PRESETS.items():
        r=simulate(p,label)
        maximum_error=max(maximum_error,r["reference_error_deg"])
        check(r["reference_error_deg"]<1e-5,label+": RK45 agrees with independent matrix exponential")
        check(abs(r["angle_deg"][0]-p.initial_angle_deg)<1e-12 and
              abs(r["speed_deg_s"][0]-p.initial_speed_deg_s)<1e-12,label+": initial conditions")
        check(load_settings(settings_json(r))==p,label+": settings round trip")
        check(len(csv_data(r).splitlines())==len(r["time_s"])+1,label+": all samples exported")
    p=Parameters(mode="free",natural_hz=1, damping=0,initial_angle_deg=30,drive_accel=0)
    r=simulate(p);t=np.array(r["time_s"]);theta=np.deg2rad(r["angle_deg"]);v=np.deg2rad(r["speed_deg_s"])
    exact=30*np.cos(2*np.pi*t)
    check(np.max(np.abs(np.array(r["angle_deg"])-exact))<1e-5,"Undamped response matches closed-form cosine")
    energy=(v*v+(2*np.pi)**2*theta*theta)/2
    check(np.ptp(energy)/energy[0]<1e-7,"Undamped free oscillator conserves normalized energy")
    p=replace(p,damping=.2)
    r=simulate(p);theta=np.deg2rad(r["angle_deg"]);v=np.deg2rad(r["speed_deg_s"])
    energy=(v*v+(2*np.pi)**2*theta*theta)/2
    check(np.max(np.diff(energy))<1e-8 and energy[-1]<energy[0]*1e-6,"Free damped energy decreases")
    p=replace(p,damping=1)
    r=simulate(p);t=np.array(r["time_s"])
    check(np.max(np.abs(np.array(r["angle_deg"])-30*(1+2*np.pi*t)*np.exp(-2*np.pi*t)))<1e-5,
          "Critical damping matches repeated-root closed form")
    p=Parameters(mode="driven",natural_hz=1,drive_hz=1,damping=0,drive_accel=1,duration_s=4)
    r=simulate(p);t=np.array(r["time_s"])
    exact=np.rad2deg(t*np.sin(2*np.pi*t)/(4*np.pi))
    check(np.max(np.abs(np.array(r["angle_deg"])-exact))<1e-5,"Undamped resonant forcing matches secular solution")
    r=simulate(Parameters(mode="free"))
    check(max(np.abs(r["angle_deg"]))==0,"Zero state without driving remains zero")
    a=simulate(Parameters());b=simulate(replace(Parameters(),wingspan=4))
    check(a["angle_deg"]==b["angle_deg"],"Geometry scale does not secretly change dynamics")
    invalid=[replace(Parameters(),natural_hz=0),replace(Parameters(),damping=-1),
             replace(Parameters(),duration_s=float('nan')),replace(Parameters(),drive_hz=True),
             replace(Parameters(),initial_angle_deg=100),replace(Parameters(),mode='unknown')]
    for p in invalid:
        try:simulate(p)
        except ValueError:checks.append("Invalid input rejected: "+str(p))
        else:raise AssertionError("Invalid input accepted")
    try:simulate(Parameters(natural_hz=.3,drive_hz=.3,damping=0,drive_accel=30))
    except ValueError as e:check("not been clipped" in str(e),"Excessive angles rejected without silent clipping")
    else:raise AssertionError("Out-of-range response accepted")
    for bad in ['[]','null','{"schema_version":1,"parameters":null}']:
        try:load_settings(bad)
        except ValueError:checks.append("Malformed settings rejected")
        else:raise AssertionError("Malformed settings accepted")
    geo=build_geometry()
    left,right=[m for m in geo["meshes"] if m["part"]]
    for angle in [-.8,0,.7]:
        l=posed_vertices(left['vertices'],-1,angle,geo['hinge']);rr=posed_vertices(right['vertices'],1,angle,geo['hinge'])
        check(np.allclose(l[:,0],-rr[:,0]) and np.allclose(l[:,1:],rr[:,1:]),"Mirrored wing symmetry at "+str(angle))
        base=np.array(right['vertices']);hinge=np.array([geo['hinge'],0,0])
        check(np.allclose(np.linalg.norm(base-hinge,axis=1),np.linalg.norm(rr-hinge,axis=1)),
              "Rigid hinge rotation preserves radius at "+str(angle))
    return {"checks":len(checks),"maximum_preset_reference_difference_deg":maximum_error,"passed":checks}


if __name__=="__main__":
    result=verify();out=Path(__file__).parent/'output';out.mkdir(exist_ok=True)
    (out/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='passed'},indent=2))
