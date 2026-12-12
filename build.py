"""Build the standalone teaching notebook and a ready-to-open offline showcase."""
from pathlib import Path
import json
import sys
import nbformat as nbf
from core import PRESETS, simulate, csv_data, settings_json
from presentation import replay_html, static_figure
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output'
OUT.mkdir(exist_ok=True)
TEMPLATE=(ROOT/'templates'/'replay.html').read_text(encoding='utf-8')


def inlined(name):
    text=(ROOT/name).read_text(encoding='utf-8')
    return '\n'.join(line for line in text.splitlines()
                     if not line.startswith(('from core import','from geometry import','from presentation import')))


def build():
    results=[simulate(p,label) for label,p in PRESETS.items()]
    showcase=replay_html(results,TEMPLATE)
    for target in [ROOT/'index.html',OUT/'index.html',OUT/'AeroMath_Showcase.html']:
        target.write_text(showcase,encoding='utf-8')
    (OUT/'sample-data.csv').write_text(csv_data(results[0]),encoding='utf-8')
    (OUT/'sample-settings.json').write_text(settings_json(results[0]),encoding='utf-8')
    (OUT/'presets.json').write_text(json.dumps(results,allow_nan=False),encoding='utf-8')
    fig=static_figure(results[0]);fig.savefig(OUT/'AeroMath_Result.png',dpi=160,facecolor=fig.get_facecolor());plt.close(fig)
    md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
    cells=[md(r'''# AeroMath
### See the equation take flight.

Explore a 3D bat whose wings follow a differential equation. Start with a prepared experiment, change one input, and connect the motion to its graph.

**Start here:** In Colab choose **Runtime → Run all**, using the standard CPU runtime. Then scroll to **Make an experiment**. In local Jupyter choose **Run All Cells**. Setup can take a minute on a new runtime.

**What this models:** an idealized linear wing oscillator. The body is held fixed. Geometry is illustrative; wingspan does not change the dynamics. This is a mathematics demonstration, not an aerodynamic flight prediction.

The notebook is standalone: it contains its source and display template, and needs no Drive mount, API key, dataset, downloaded model or sibling Python file.'''),
    md('## 1. Set up the Python tools\nThis cell installs only missing standard packages. No GPU is used. Re-run all cells after a Colab runtime reset.'),
    code('''import importlib.util, subprocess, sys
dependencies = {"numpy": "numpy>=1.26,<3", "scipy": "scipy>=1.11,<2",
    "plotly": "plotly>=5.24,<8", "matplotlib": "matplotlib>=3.8,<4",
    "ipywidgets": "ipywidgets>=8.1,<9"}
missing = [spec for module, spec in dependencies.items() if importlib.util.find_spec(module) is None]
if missing:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", *missing])
import numpy as np
from IPython.display import display, HTML
print("Python", sys.version.split()[0], "· scientific tools ready")'''),
    md(r'''## 2. Define the experiment

\[
\theta''+2\zeta\omega_n\theta'+\omega_n^2\theta=a\cos(\omega_d t),\qquad \omega_n=2\pi f_n
\]

The state is \(y=[\theta,v]\), giving \(\theta'=v\) and \(v'=a\cos(\omega_dt)-2\zeta\omega_nv-\omega_n^2\theta\).

- **Release:** set the driving term to zero and specify an initial angle/speed.
- **Driven:** combine the initial response with periodic forcing.
- Time uses seconds, internal angles radians, displayed angles degrees, frequency Hz, and driving strength rad/s².
- The eigenvalues of \(\begin{bmatrix}0&1\\-\omega_n^2&-2\zeta\omega_n\end{bmatrix}\) describe the **natural** response. They do not replace the driving frequency.

RK45 solves the initial-value problem. A separate augmented matrix-exponential solution checks the numerical response. This reference is evaluated in floating point, not an exact-arithmetic proof. The solver uses tight tolerances and smaller internal steps than the animation needs.

This project directly supports syllabus **Unit I (eigenvalues)** and **Unit V (higher-order homogeneous and non-homogeneous linear ODEs)**. RK45 is our implementation choice. Converting to first-order state equations does not cover every Unit IV exercise.'''),
    code(inlined('core.py')),
    md('## 3. Turn the angle into geometry\nCubic Bézier curves describe a scalloped wing boundary. Small triangle meshes fill the wings; ellipsoids form the body. Mirrored shoulder rotations preserve each wing’s dimensions. A lightweight 3D canvas renderer projects this geometry into the display.'),
    code(inlined('geometry.py')),
    md('### Display template\nThe self-contained replay includes its JavaScript. This long cell is display code; you can collapse it while studying the mathematics.'),
    code('VIEWER_TEMPLATE = '+repr(TEMPLATE),metadata={'jupyter':{'source_hidden':True},'collapsed':True}),
    code(inlined('presentation.py'),metadata={'jupyter':{'source_hidden':True},'collapsed':True}),
    md('## 4. Inspect a calculated example\nThe static result remains readable even if a notebook viewer blocks interactive outputs. The 3D pose is taken from the first maximum absolute angle in the run.'),
    code('''starter_results = [simulate(p, label) for label, p in PRESETS.items()]
default_result = starter_results[0]
fig = static_figure(default_result)
import io
from IPython.display import Image
image_buffer = io.BytesIO()
fig.savefig(image_buffer, format="png", dpi=150, facecolor=fig.get_facecolor())
display(Image(data=image_buffer.getvalue()))
import matplotlib.pyplot as plt
plt.close(fig)
print(f"Peak |angle|: {default_result['peak_angle_deg']:.2f}°")
print(f"Maximum matrix-reference difference: {default_result['reference_error_deg']:.2e}°")'''),
    md('''## 5. Make an experiment

1. Explore the six **already calculated presets** in the viewer.
2. Use the notebook controls to edit parameters. Changes are **pending** until you press **Calculate simulation**.
3. Play, pause, scrub the time slider, rotate the bat and switch graphs. Playback speed changes viewing time only.
4. Download the last calculated result as HTML, CSV, settings JSON or PNG. Re-load settings using **Load settings JSON**, then Calculate.

The replay is independent of the Python controls: its preset buttons select completed experiments, while the controls above it create a new experiment. Downloaded HTML can replay offline; arbitrary new settings require this notebook.

If a run exceeds 80°, the notebook explains how to reduce it and retains your previous valid result. It does not clip the mathematics to fit the drawing.'''),
    code(inlined('notebook_ui.py'),metadata={'jupyter':{'source_hidden':True},'collapsed':True}),
    code('workspace = launch_workspace(VIEWER_TEMPLATE, starter_results)'),
    md('''## 6. Explain it in your viva

Try these in order:

- **Release & decay:** why do the peaks get smaller? Damping removes energy from the unforced model.
- **No damping:** why does the model keep moving? The ideal unforced oscillator conserves normalized energy.
- **Slow return:** why does it stop oscillating? Its natural eigenvalues are real and negative.
- **Gentle flapping vs Strong damping:** what changes under the same periodic input?
- **Near resonance:** why can matching the driving and natural frequencies increase the response? Damping still matters.

Read the angle-time graph first, then angular speed, then the phase trajectory. The vertical graph marker and bat use the same simulation clock. Maximum absolute angle is measured over the entire run, not the current frame.

**Limits:** no lift, drag, tissue mechanics or biological validation; fixed body; mirrored identical wings; linear coefficients; finite demonstration window. Colab sessions expire and temporary files can disappear, so download your outputs. A local Jupyter installation runs the same notebook after dependencies are installed. Animation performance depends on your browser.

**References**

- [SciPy initial-value solver](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html)
- [SciPy matrix exponential](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.expm.html)
- [Colab resource and runtime limits](https://research.google.com/colaboratory/faq.html)
- [Jupyter installation](https://jupyter.org/install)
- Supplied college syllabus, Computational Mathematics Lab R25MTH2121, printed pp. 88–89.'''),
    md('## 7. Check the example\nThese checks run automatically with Run all. The source package includes broader closed-form, energy, geometry, validation and export checks.'),
    code('''assert max(r["reference_error_deg"] for r in starter_results) < 1e-5
assert all(abs(r["angle_deg"][0] - r["parameters"]["initial_angle_deg"]) < 1e-12 for r in starter_results)
assert all(load_settings(settings_json(r)) == Parameters(**r["parameters"]) for r in starter_results)
print("All six presets agree with the matrix-exponential reference within 0.00001°.")
print("Initial conditions and exported settings checked.")''')]
    nb=nbf.v4.new_notebook(cells=cells,metadata={
        'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},
        'language_info':{'name':'python','version':sys.version.split()[0]},
        'colab':{'name':'AeroMath.ipynb','provenance':[]},
        'aeromath':{'model_version':1,'source':'Generated from the included Python source; all notebook code is embedded.'}})
    nbf.validate(nb)
    nbf.write(nb,ROOT/'AeroMath.ipynb')
    print(json.dumps({'notebook':str(ROOT/'AeroMath.ipynb'),'presets':len(results),
                      'html_bytes':(OUT/'AeroMath_Showcase.html').stat().st_size,
                      'maximum_reference_difference_deg':max(r['reference_error_deg'] for r in results)},indent=2))
    return nb


if __name__=='__main__':build()
