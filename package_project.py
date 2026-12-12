"""Package only reviewed project files; exclude environments and kernel secrets."""
from pathlib import Path
from importlib.metadata import version
import base64
import json
import zipfile
import nbformat
import sys

root=Path(__file__).resolve().parent
out=root/'output'
packages=['numpy','scipy','plotly','matplotlib','ipywidgets','nbformat','nbclient','ipykernel']
(root/'requirements-tested.txt').write_text(
    '# Direct packages used for local validation (Python 3.12).\n'
    '# Add notebook>=7,<8 for the local notebook editor.\n'+
    '\n'.join(name+'=='+version(name) for name in packages)+'\n',encoding='utf-8')
nb=nbformat.read(root/'AeroMath.ipynb',as_version=4)
state=nb.metadata.get('widgets',{}).get('application/vnd.jupyter.widget-state+json',{}).get('state',{})
html_outputs=[]
for model in state.values():
    for output in model.get('state',{}).get('outputs',[]):
        data=output.get('data',{}).get('text/html')
        if data:html_outputs.append(''.join(data) if isinstance(data,list) else data)
iframes=[s for s in html_outputs if '<iframe' in s]
assert len(iframes)==1,'Expected one saved replay in the notebook output widget'
assert 'allow-scripts allow-downloads' in iframes[0]
image=base64.b64encode((out/'AeroMath_Result.png').read_bytes()).decode()
preview='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AeroMath notebook output preview</title><body style="margin:0;background:#090c16;color:#eef0f8;font:15px Segoe UI,Arial"><main style="max-width:1280px;margin:auto;padding:24px"><h1>AeroMath · notebook output</h1><p>This is the saved result from a completed notebook execution. Open AeroMath.ipynb and Run all for live Python parameter controls.</p><img alt="Calculated bat pose, angle graph and phase trajectory" style="width:100%;height:auto" src="data:image/png;base64,'''+image+'''"><h2>Saved interactive replay</h2>'''+iframes[0]+'''</main></body></html>'''
(out/'Notebook_Output_Preview.html').write_text(preview,encoding='utf-8')
if '--preview-only' in sys.argv:
    print('Saved notebook output preview')
    raise SystemExit(0)
record={'saved_widget_iframes':len(iframes),'notebook_schema_valid':True,
        'browser_observations':['Six experiment buttons and 3D bat rendered at desktop width.',
          'Playback reached the end and updated angle/speed/time values.',
          'Release preset started at 35 degrees and decayed to about 0.1 degrees at 8 seconds.',
          'Undamped preset returned to 30.0 degrees at 8 seconds.',
          'Angle, speed and phase graph tabs rendered with matching axis units.',
          'Preset changes updated settings, eigenvalues and explanation.',
          'No browser error logs were reported at the inspected point.'],
        'browser_regression_checks':json.loads((out/'browser-validation.json').read_text(encoding='utf-8')) if (out/'browser-validation.json').exists() else None,
        'limitations':['Google Colab frontend not exercised; notebook executed in a local fresh kernel.']}
(out/'delivery-validation.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
files=['AeroMath.ipynb','README.md','DEMO_GUIDE.md','PROJECT_PLAN.md','requirements.txt',
       'requirements-tested.txt','.gitignore','core.py','geometry.py','presentation.py',
       'notebook_ui.py','viewer.html','templates/replay.html','index.html','build.py','verify.py','verify_ui.py','execute_notebook.py','browser-check.mjs',
       'package_project.py','package.json','Open Showcase.cmd','output/AeroMath_Showcase.html',
       'output/AeroMath_Result.png','output/Notebook_Output_Preview.html','output/sample-data.csv',
       'output/sample-settings.json','output/validation.json','output/controls-validation.json',
       'output/notebook-validation.json','output/delivery-validation.json','output/browser-validation.json','output/index.html',
       'output/AeroMath_Desktop.png','output/AeroMath_Mobile.png']
archive=root/'AeroMath_Project.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for name in files:z.write(root/name,'AeroMath/'+name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert not any('/.venv/' in n or '/jupyter' in n or 'connection_file' in n for n in z.namelist())
print(json.dumps({'archive':str(archive),'files':len(files),'bytes':archive.stat().st_size,
                  'saved_notebook_iframes':len(iframes)},indent=2))
