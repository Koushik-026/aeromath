"""Execute the standalone notebook in a fresh, project-local Python kernel."""
import json
import os
from pathlib import Path
import sys
import time
import asyncio
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
import nbformat
from nbclient import NotebookClient

root=Path(__file__).resolve().parent
kernel=root/'output'/'jupyter'/'kernels'/'aeromath-local'
kernel.mkdir(parents=True,exist_ok=True)
(kernel/'kernel.json').write_text(json.dumps({
    'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],
    'display_name':'AeroMath validation','language':'python'}),encoding='utf-8')
os.environ['JUPYTER_PATH']=str(root/'output'/'jupyter')
os.environ['JUPYTER_RUNTIME_DIR']=str(root/'output'/'jupyter-runtime')
Path(os.environ['JUPYTER_RUNTIME_DIR']).mkdir(exist_ok=True)
work=root/'output'/'notebook-run';work.mkdir(exist_ok=True)
nb=nbformat.read(root/'AeroMath.ipynb',as_version=4)
start=time.perf_counter()
client=NotebookClient(nb,timeout=240,startup_timeout=180,kernel_name='aeromath-local',resources={'metadata':{'path':str(work)}})
client.on_cell_start=lambda cell,cell_index: print('Executing cell',cell_index+1,cell.cell_type,flush=True)
client.execute()
nbformat.validate(nb)
nbformat.write(nb,root/'AeroMath.ipynb')
report={'executed_code_cells':sum(c.cell_type=='code' for c in nb.cells),
        'elapsed_seconds':round(time.perf_counter()-start,2),
        'error_outputs':sum(o.output_type=='error' for c in nb.cells if c.cell_type=='code' for o in c.outputs),
        'png_outputs':sum('image/png' in o.get('data',{}) for c in nb.cells if c.cell_type=='code' for o in c.outputs),
        'html_outputs':sum('text/html' in o.get('data',{}) for c in nb.cells if c.cell_type=='code' for o in c.outputs)}
(root/'output'/'notebook-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
