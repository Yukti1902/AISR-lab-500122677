"""Experiment 1: time and frequency domain, and the pendulum."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from scipy.integrate import solve_ivp
from common import plt, save, dump

E = "exp01-signals"
R = {}

# ---- Example 1: build a signal, read its spectrum
fs, T = 500.0, 2.0
t = np.arange(0, T, 1 / fs)
N = t.size
rng = np.random.default_rng(0)
x = (1.00 * np.sin(2 * np.pi * 5 * t) + 0.50 * np.sin(2 * np.pi * 20 * t)
     + 0.25 * np.sin(2 * np.pi * 50 * t) + 0.20 * rng.standard_normal(N))
X = np.fft.rfft(x)
f = np.fft.rfftfreq(N, d=1 / fs)
amp = np.abs(X) * 2.0 / N
amp[0] /= 2.0
peaks = [(float(f[i]), float(amp[i])) for i in np.where(amp > 0.1)[0]]
R["signal"] = dict(fs=fs, T=T, N=N, df=fs / N, nyquist=fs / 2, peaks=peaks,
                   noise_floor_max=float(np.max(np.delete(amp, np.where(amp > 0.1)[0]))))

fig, ax = plt.subplots(figsize=(8, 2.8))
m = t <= 0.5
ax.plot(t[m], x[m], lw=0.9, color="#1f3b73")
ax.set_xlabel("time (s)"); ax.set_ylabel("amplitude (arb. units)")
save(fig, E, "fig1_1_time_signal.png")

fig, ax = plt.subplots(figsize=(8, 2.8))
ax.plot(f, amp, lw=0.9, color="#1f3b73")
for fr, a in peaks:
    ax.annotate(f"{fr:.1f} Hz, {a:.3f}", (fr, a), xytext=(4, 4), textcoords="offset points", fontsize=8)
ax.set_xlim(0, 70)
ax.set_xlabel("frequency (Hz)"); ax.set_ylabel("amplitude (arb. units)")
save(fig, E, "fig1_2_spectrum.png")

# leakage check, T = 1.7 s
t2 = np.arange(0, 1.7, 1 / fs)
x2 = np.sin(2 * np.pi * 5 * t2) + 0.5 * np.sin(2 * np.pi * 20 * t2) + 0.25 * np.sin(2 * np.pi * 50 * t2)
a2 = np.abs(np.fft.rfft(x2)) * 2 / t2.size
f2 = np.fft.rfftfreq(t2.size, 1 / fs)
R["leakage_T1p7"] = dict(df=fs / t2.size, peak_near5=float(a2[np.argmin(abs(f2 - 5))]),
                         bins_above_0p05=int(np.sum(a2 > 0.05)))

# ---- Example 2: aliasing
fs_a = 8.0
t_a = np.arange(0, 1.0, 1 / fs_a)
x_a = np.sin(2 * np.pi * 5 * t_a)
X_a = np.fft.rfft(x_a)
f_a = np.fft.rfftfreq(t_a.size, d=1 / fs_a)
R["alias"] = dict(fs=fs_a, nyquist=fs_a / 2, peak=float(f_a[np.argmax(np.abs(X_a))]))
tc = np.linspace(0, 1, 2000)
fig, ax = plt.subplots(figsize=(8, 2.8))
ax.plot(tc, np.sin(2 * np.pi * 5 * tc), lw=1, label="true 5 Hz", color="#1f3b73")
ax.plot(tc, -np.sin(2 * np.pi * 3 * tc), lw=1, ls="--", label="apparent 3 Hz", color="#c0392b")
ax.plot(t_a, x_a, "ko", ms=5, label="samples at 8 Hz")
ax.set_xlabel("time (s)"); ax.set_ylabel("amplitude (arb. units)"); ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0))
save(fig, E, "fig1_3_aliasing.png")

# ---- Example 3: pendulum
g, L = 9.81, 1.0


def pendulum(t, y, b):
    th, om = y
    return [om, -b * om - (g / L) * np.sin(th)]


def simulate(theta0_deg, b, T=20.0, n=4000):
    te = np.linspace(0, T, n)
    s = solve_ivp(pendulum, [0, T], [np.deg2rad(theta0_deg), 0.0], args=(b,),
                  t_eval=te, rtol=1e-9, atol=1e-12)
    return s.t, s.y[0], s.y[1]


def period_zero_cross(tt, th):
    s = np.sign(th)
    idx = np.where((s[:-1] < 0) & (s[1:] >= 0))[0]           # upward crossings
    tz = tt[idx] - th[idx] * (tt[idx + 1] - tt[idx]) / (th[idx + 1] - th[idx])
    return float(np.mean(np.diff(tz)))


def period_spectrum(tt, th):
    fs2 = 1 / (tt[1] - tt[0])
    A = np.abs(np.fft.rfft(th)); fr = np.fft.rfftfreq(th.size, 1 / fs2)
    return float(1 / fr[1:][np.argmax(A[1:])])


T0 = 2 * np.pi * np.sqrt(L / g)
R["T0"] = T0
rows = []
for a in (5, 30, 45, 60, 95, 120, 135, 150, 175):
    tt, th, _ = simulate(a, 0.0, T=60.0, n=12000)
    rows.append(dict(amp=a, zc=period_zero_cross(tt, th), spec=period_spectrum(tt, th)))
R["period_table"] = rows

damp = [(0.0, "undamped b = 0"), (0.3, "light b = 0.3 s$^{-1}$"), (2.0, "heavy b = 2.0 s$^{-1}$")]
fig, ax = plt.subplots(figsize=(8, 2.8))
for b, lab in damp:
    tt, th, _ = simulate(40, b)
    ax.plot(tt, np.rad2deg(th), lw=1, label=lab)
ax.set_xlabel("time (s)"); ax.set_ylabel("angle (deg)"); ax.legend(loc="upper right")
save(fig, E, "fig1_4_pendulum_damping.png")

fig, (a1, a2_) = plt.subplots(1, 2, figsize=(9, 3.4))
for b, lab in damp:
    tt, th, om = simulate(40, b)
    a1.plot(np.rad2deg(th), om, lw=1, label=lab)
a1.set_xlabel("angle (deg)"); a1.set_ylabel("angular velocity (rad/s)"); a1.legend(fontsize=7)
amps = np.arange(5, 176, 5)
per = []
for a in amps:
    tt, th, _ = simulate(a, 0.0, T=60.0, n=24000)
    per.append(period_zero_cross(tt, th))
a2_.plot(amps, per, "o-", ms=3, label="measured (zero crossings)")
a2_.axhline(T0, ls="--", color="k", lw=0.8, label=f"small-angle $T_0$ = {T0:.3f} s")
a2_.set_xlabel("initial amplitude (deg)"); a2_.set_ylabel("period (s)"); a2_.legend(fontsize=7)
save(fig, E, "fig1_5_phase_and_period.png")

zc5 = [r for r in rows if r["amp"] == 5][0]
R["zc_5deg_err_pct"] = 100 * (zc5["zc"] - T0) / T0
dump(E, R)
print(R)
