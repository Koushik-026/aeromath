# AeroMath — see the equation take flight

An educational Python/Colab showcase for Computational Mathematics Lab
(R25MTH2121, supplied syllabus printed pages 88–89).

## Users and workflow

Students explore presets and change one variable at a time; teachers inspect the
equations, graphs and solver checks. Choose a preset, edit inputs, calculate,
play/pause/scrub, inspect the evidence, then download the experiment.
Edited controls are pending until Calculate is pressed. The displayed result and
exports always retain the settings that actually produced that result.

## Model

theta'' + 2*zeta*wn*theta' + wn^2*theta = a*cos(wd*t), wn=2*pi*fn.
Angles use radians internally and degrees in the interface. Time is seconds,
frequency is hertz, and a is normalized angular acceleration in rad/s².
Free mode sets a=0. Initial angle and angular speed are explicit.

RK45 computes the solution. An independent constant augmented matrix exponential
checks it, including critical damping and undamped resonance. Eigenvalues of the
2x2 unforced system explain its natural response. This directly supports Unit I
and Unit V. RK45 is an implementation method, not a claim that the syllabus
specifies it. Converting to a first-order system does not cover all of Unit IV.

## Geometry and rendering

Mathematical meshes form a bat. Rotation about mirrored shoulder hinges uses
the calculated angle, with a fixed body. A lightweight Canvas renderer projects
the 3D geometry and avoids heavy per-frame Plotly surface rebuilds. Plotly renders
the scientific graphs; the animation and graph time markers share a clock.
Wingspan affects geometry only. There is no claim of lift, realistic bat anatomy,
or aerodynamic forward motion. Runs exceeding 80 degrees are rejected with an
explanation instead of being clipped. Numerical sampling and playback speed are
independent.

## Delivery and limits

- Standalone Colab notebook with all source embedded; no Drive mount or API keys.
- The same notebook can run in local Jupyter with the supplied requirements.
- Self-contained HTML replay with bundled scripts and precomputed experiments.
  Replay controls do not run Python or calculate arbitrary new parameters.
- CSV, JSON settings, static result plot and a short demonstration guide.
- Colab runtimes may expire and temporary files may disappear. Download results.
- Browser performance is device dependent; lower drawing quality does not change
  the solver data. No GPU runtime is needed for the intended calculation.

## Completion checks

Numerical agreement, initial conditions, damping regimes, near-resonance and
zero-input cases, invalid inputs and range rejection, geometry symmetry and rigid
rotation, top-to-bottom notebook execution, export consistency, browser playback,
scrubbing, replay selection and resizing. Keep actual results in output/validation.json.

## Primary references

- https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html
- https://research.google.com/colaboratory/faq.html
- https://plotly.com/python/interactive-html-export/
- https://jupyter.org/install
