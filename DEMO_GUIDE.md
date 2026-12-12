# Presenting AeroMath

## Before the demonstration

Keep `index.html` downloaded on the demonstration laptop. It is the
offline fallback and does not need Python. For live parameter changes, upload
`AeroMath.ipynb` to Colab, choose CPU and Run all before you begin. Keep the
notebook's controls and the replay visible. Do not depend on an old Colab session.

## A four-minute walkthrough

**0:00 — Introduce the question.**
“Can we turn a differential equation into a visible movement and explain what
each parameter changes? AeroMath uses a simplified wing oscillator to do that.”

**0:30 — Play Gentle flapping.**
Rotate the bat, pause and scrub the timeline. Switch between angle, angular speed
and phase. Point out that every view comes from the same calculated experiment.
The body is fixed; this is a wing-motion study.

**1:10 — Choose Release & decay.**
Show the decreasing peaks. Explain that the wing starts at 35° with no external
driving force. Damping removes energy from the ideal oscillator.

**1:45 — Choose No damping, then Slow return.**
The first keeps oscillating in the ideal model. The second is overdamped: it
returns without natural oscillations. Open “Understand this experiment” to show
the natural eigenvalues and their relationship to the response.

**2:20 — Choose Near resonance.**
The input frequency matches the undamped natural frequency. Low damping permits
a larger response. Do not claim that every parameter combination has a steady
response: undamped resonance grows in this ideal model.

**2:50 — Use the notebook controls.**
Change damping from 0.18 to 0.40. Point to “Changes pending”. Press Calculate and
compare the new graph. Explain that a slider edit cannot change an already
computed result until recalculation finishes.

**3:30 — Explain the evidence and save it.**
Show the numerical/reference comparison. Download the JSON settings and CSV.
The matrix-exponential reference independently checks the RK45 integration;
agreement is numerical evidence, not experimental validation of real bat flight.

## Likely viva questions

**Why a second-order equation?** Angular acceleration depends on angle, angular
speed and the external input. The two initial conditions specify the starting
angle and angular speed.

**Why convert to two first-order equations?** The numerical solver works with
the state vector `[angle, angular speed]` and its time derivative.

**What do the eigenvalues tell you?** They describe the homogeneous/natural
response. Negative real parts imply decay; complex parts imply oscillation.
Purely imaginary eigenvalues occur in the ideal undamped natural system. The
external driving frequency is a separate quantity.

**What does damping equal to one mean?** Critical damping of the natural model.
The repeated eigenvalue is handled by the matrix-exponential reference.

**Why does wingspan not change the frequency?** This version keeps geometry and
oscillator parameters separate. A physical model would connect size to inertia,
stiffness and aerodynamic effects using additional assumptions or measurements.

**Why not just use a sine wave for the animation?** A prescribed sine wave would
not show how initial conditions, damping and forcing combine to create a
response. Here, angle is an output of an initial-value problem.

**Does it really fly?** It visually flaps using a computed wing angle. It does
not predict lift, drag or body translation.

**Can it work offline?** The downloaded replay works offline for prepared runs.
New simulations can run offline in local Jupyter after dependencies are installed.
