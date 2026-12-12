# AeroMath

**See the equation take flight.**

AeroMath turns a differential equation into an animated 3D wing motion. It was
built for Computational Mathematics Lab to explore damping, eigenvalues and
periodic forcing through experiments you can see and change.

[Live demo](https://koushik-026.github.io/aeromath/) · [Google Colab notebook](https://colab.research.google.com/github/Koushik-026/aeromath/blob/main/AeroMath.ipynb)

![AeroMath simulation and graphs](assets/preview.png)

## Try it

Open the [live showcase](https://koushik-026.github.io/aeromath/) to start exploring.

Download the repository and open **index.html** in Chrome or Edge. On Windows,
you can also double-click **Open Showcase.cmd**.

The showcase includes six calculated experiments. Choose an experiment, press
Play, move the timeline, and compare the angle, angular-speed and phase graphs.
CSV and settings downloads follow the experiment you select. Everything needed
for playback is included in the HTML file.

## Create your own experiment

[Open the notebook in Google Colab](https://colab.research.google.com/github/Koushik-026/aeromath/blob/main/AeroMath.ipynb).
Run all cells using a CPU runtime, choose a preset, change a parameter, then
press **Calculate simulation**. You can download the result as HTML, CSV, JSON
settings or a plot.

The notebook runs the Python calculations. The HTML showcase replays the six
prepared runs. Colab may need an internet connection to install dependencies.
Download your results before the runtime disconnects.

For local Jupyter, use Python 3.10 or later.

```sh
git clone https://github.com/Koushik-026/aeromath.git
cd aeromath
python -m venv .venv
```

Activate the environment with `.venv\Scripts\activate` on Windows or
`source .venv/bin/activate` on macOS/Linux, then run

```sh
python -m pip install -r requirements.txt
python -m notebook AeroMath.ipynb
```

## How it works

```text
theta'' + 2*zeta*wn*theta' + wn^2*theta = a*cos(wd*t)
wn = 2*pi*natural_frequency_hz
wd = 2*pi*driving_frequency_hz
```

SciPy RK45 calculates the wing angle and angular speed. An augmented matrix
exponential provides an independent numerical reference. The eigenvalues of the
unforced system explain whether its natural motion oscillates or returns slowly
to equilibrium.

The model has a fixed body, mirrored wings and constant coefficients. Wingspan
changes the drawing scale. The equations describe an ideal oscillator, with no
aerodynamic lift or measured animal data. Responses above 80 degrees are rejected.

## Source and checks

| File | Purpose |
| --- | --- |
| `AeroMath.ipynb` | Standalone notebook with controls and saved output |
| `core.py` | Model, solver, validation and data exports |
| `geometry.py` | Wing shape and hinge rotations |
| `presentation.py`, `notebook_ui.py` | Graphs, replay exports and notebook controls |
| `templates/replay.html` | Source template for the showcase |
| `build.py` | Regenerates the notebook and showcase |
| `DEMO_GUIDE.md` | Presentation walkthrough and viva notes |

```sh
python verify.py
python verify_ui.py
```

These check numerical agreement, known analytical solutions, geometry, parameter
validation and exports. To check browser playback, install Node.js and run

```sh
npm install --no-save --package-lock=false playwright
npx playwright install chromium
npm run test:browser
```

`python build.py` regenerates the showcase and notebook. It clears the notebook's
saved outputs. Run the notebook again to save fresh results. Generated files and
check records are written to `output/`.

## References

- [SciPy initial-value solver](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html)
- [SciPy matrix exponential](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.expm.html)
- [Google Colab FAQ](https://research.google.com/colaboratory/faq.html)
