"""Check Python control state without depending on a particular notebook frontend."""
import json
import tempfile
from pathlib import Path
import notebook_ui as ui
from core import PRESETS,simulate,load_settings
from presentation import save_experiment

root=Path(__file__).resolve().parent
template=(root/'templates'/'replay.html').read_text(encoding='utf-8')
ui.display=lambda *a,**k:None
ui.show_replay=lambda *a,**k:None
results=[simulate(p,label) for label,p in PRESETS.items()]
w=ui.launch_workspace(template,results)
checks=[]
def check(value,label):
    if not value:raise AssertionError(label)
    checks.append(label)
check(not w['state']['pending'],'Initial viewer corresponds to calculated presets')
w['fields']['damping'].value=.4
check(w['state']['pending'] and w['state']['result']['parameters']['damping']==.18,'Edits remain pending and do not relabel old results')
w['calculate']()
check(not w['state']['pending'] and w['state']['result']['parameters']['damping']==.4,'Calculate replaces result with matching settings')
w['preset'].value='Release & decay'
check(w['mode'].value=='free' and w['fields']['drive_accel'].disabled and w['fields']['initial_angle_deg'].value==35,'Release preset configures model and disables driving controls')
w['calculate']()
check(w['state']['result']['parameters']['mode']=='free','Release calculation uses free equation')
old=w['state']['result']
w['mode'].value='driven';w['fields']['natural_hz'].value=.3;w['fields']['drive_hz'].value=.3
w['fields']['drive_accel'].value=30;w['fields']['damping'].value=0
w['calculate']()
check(w['state']['result'] is old and w['state']['pending'],'Invalid response retains valid previous result and pending edits')
check('not been clipped' in w['status'].value,'Out-of-range explanation is shown')
paths=save_experiment(old,root/'output'/'export-check',template)
check(all(p.is_file() and p.stat().st_size>100 for p in paths.values()),'All four export formats are generated')
check(load_settings(paths['json'].read_text()).mode=='free','Exports use the last result, not pending controls')
check(len(paths['csv'].read_text().splitlines())==len(old['time_s'])+1,'CSV sample count matches the simulation')
report={'checks':len(checks),'passed':checks}
(root/'output'/'controls-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
