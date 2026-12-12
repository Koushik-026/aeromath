"""AeroMath's normalized linear wing oscillator. All calculation angles are radians."""
from dataclasses import dataclass, asdict
import csv
import io
import json
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm


@dataclass(frozen=True)
class Parameters:
    mode: str = "driven"
    natural_hz: float = 1.2
    drive_hz: float = 0.85
    damping: float = 0.18
    drive_accel: float = 16.0
    initial_angle_deg: float = 0.0
    initial_speed_deg_s: float = 0.0
    duration_s: float = 8.0
    wingspan: float = 3.0

    def validate(self):
        if self.mode not in ("free", "driven"):
            raise ValueError("Choose release (free) or driven motion.")
        bounds = {"natural_hz": (0.3, 3), "drive_hz": (0.1, 3),
                  "damping": (0, 1.5), "drive_accel": (0, 30),
                  "initial_angle_deg": (-60, 60), "initial_speed_deg_s": (-180, 180),
                  "duration_s": (2, 12), "wingspan": (1.5, 4.0)}
        for name, (low, high) in bounds.items():
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float, np.number)):
                raise ValueError(f"{name} must be a finite number.")
            if not math.isfinite(float(value)) or not low <= value <= high:
                raise ValueError(f"{name} must be between {low} and {high}.")
        return self


PRESETS = {
    "Gentle flapping": Parameters(),
    "Release & decay": Parameters(mode="free", natural_hz=1.0, damping=0.12,
                                   initial_angle_deg=35, drive_accel=0),
    "Near resonance": Parameters(natural_hz=1.2, drive_hz=1.2, damping=0.08,
                                 drive_accel=8),
    "Strong damping": Parameters(damping=0.8),
    "No damping": Parameters(mode="free", natural_hz=1.0, damping=0,
                             initial_angle_deg=30, drive_accel=0),
    "Slow return": Parameters(mode="free", damping=1.3, initial_angle_deg=35,
                              drive_accel=0),
}


def state_matrix(p):
    w = 2 * np.pi * p.natural_hz
    return np.array([[0.0, 1.0], [-w*w, -2*p.damping*w]])


def matrix_reference(p, times):
    """Semi-analytical matrix exponential; handles repeated roots and resonance.

    Augment theta,v with cos(wd*t), sin(wd*t). A constant 4x4 matrix then
    generates the forced solution. This is independent of RK45 time stepping.
    """
    a = np.zeros((4, 4))
    a[:2, :2] = state_matrix(p)
    a[1, 2] = p.drive_accel if p.mode == "driven" else 0.0
    wd = 2*np.pi*p.drive_hz
    a[2, 3], a[3, 2] = -wd, wd
    y = np.array([np.deg2rad(p.initial_angle_deg),
                  np.deg2rad(p.initial_speed_deg_s), 1.0, 0.0])
    # The supplied output times are uniform. Reuse one transition matrix.
    step = expm(a * (times[1] - times[0]))
    result = np.empty((len(times), 2))
    result[0] = y[:2]
    for i in range(1, len(times)):
        y = step @ y
        result[i] = y[:2]
    return result


def simulate(parameters=None, label="Custom experiment", enforce_range=True):
    p = (parameters or Parameters()).validate()
    w, wd = 2*np.pi*p.natural_hz, 2*np.pi*p.drive_hz
    a = p.drive_accel if p.mode == "driven" else 0.0
    def rhs(t, y):
        return [y[1], a*np.cos(wd*t) - 2*p.damping*w*y[1] - w*w*y[0]]
    times = np.linspace(0, p.duration_s, math.ceil(p.duration_s*240)+1)
    sol = solve_ivp(rhs, (0, p.duration_s),
                    np.deg2rad([p.initial_angle_deg, p.initial_speed_deg_s]),
                    t_eval=times, rtol=1e-9, atol=1e-11,
                    max_step=1/(max(p.natural_hz, p.drive_hz)*48))
    if not sol.success or not np.isfinite(sol.y).all():
        raise ValueError("The numerical solver could not complete this experiment.")
    ref = matrix_reference(p, times)
    angle, speed = np.rad2deg(sol.y)
    peak = float(np.max(np.abs(angle)))
    if enforce_range and peak > 80:
        raise ValueError(f"This run reaches {peak:.1f} degrees, beyond the 80 degree display range. "
                         "Reduce driving strength or initial speed, or increase damping. "
                         "The calculated angles have not been clipped.")
    error = float(np.max(np.abs(angle-np.rad2deg(ref[:, 0]))))
    eig = np.linalg.eigvals(state_matrix(p))
    if p.damping == 0:
        behavior = "Undamped natural response"
    elif p.damping < 1:
        behavior = "Underdamped natural response"
    elif p.damping == 1:
        behavior = "Critically damped natural response"
    else:
        behavior = "Overdamped natural response"
    return {"label": str(label), "parameters": asdict(p), "time_s": times.tolist(),
            "angle_deg": angle.tolist(), "speed_deg_s": speed.tolist(),
            "reference_angle_deg": np.rad2deg(ref[:, 0]).tolist(),
            "peak_angle_deg": peak, "peak_speed_deg_s": float(np.max(np.abs(speed))),
            "reference_error_deg": error,
            "eigenvalues": [{"real": float(v.real), "imag": float(v.imag)} for v in eig],
            "behavior": behavior, "sample_rate_hz": 240,
            "model": "theta'' + 2*zeta*wn*theta' + wn^2*theta = a*cos(wd*t)",
            "units": {"time_s": "s", "angle_deg": "degree", "speed_deg_s": "degree/s",
                      "drive_accel": "radian/s^2", "wingspan": "visual model units"},
            "assumptions": ["Idealized linear oscillator; no aerodynamic forces.",
                            "Body held fixed. Wingspan changes geometry only.",
                            "Natural eigenvalues describe the homogeneous response, not the forcing."]}


def csv_data(result):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["time_s", "angle_deg", "angular_speed_deg_s", "reference_angle_deg"])
    writer.writerows(zip(result["time_s"], result["angle_deg"], result["speed_deg_s"],
                         result["reference_angle_deg"]))
    return stream.getvalue()


def settings_json(result):
    return json.dumps({"schema_version": 1, "parameters": result["parameters"],
                       "model": result["model"], "units": result["units"],
                       "assumptions": result["assumptions"]}, indent=2, allow_nan=False)


def load_settings(text):
    obj = json.loads(text)
    if not isinstance(obj,dict) or type(obj.get("schema_version")) is not int or obj.get("schema_version") != 1:
        raise ValueError("Unsupported settings version. Use an AeroMath version 1 settings file.")
    if not isinstance(obj.get("parameters"),dict):
        raise ValueError("Settings must contain a parameters object.")
    return Parameters(**obj["parameters"]).validate()
