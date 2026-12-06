import math
import numpy as np
import matplotlib.pyplot as plt
from beam_solver import solve_beam, slope, deflection
from beam_drawing import plot_everything

# ---------- INPUTS ----------
# ---------- INPUTS ----------
choice = input("Support type (1 = simply supported, 2 = cantilever): ")
if choice == "2":
    support = "Cantilever"
else:
    support = "Simply supported"
L = float(input("Beam length (m): "))
EI = float(input("EI (kNm²): "))

point_loads = []
n = int(input("How many point loads? "))
for i in range(n):
    P = float(input(f"  Point load {i + 1} size (kN, down = +): "))
    a = float(input(f"  Point load {i + 1} position (m): "))
    point_loads.append((P, a))

moments = []
n = int(input("How many moments? "))
for i in range(n):
    M0 = float(input(f"  Moment {i + 1} size (kNm, clockwise = +): "))
    a = float(input(f"  Moment {i + 1} position (m): "))
    moments.append((M0, a))

dist_loads = []
n = int(input("How many distributed loads? "))
for i in range(n):
    w1 = float(input(f"  Distributed load {i + 1} start value (kN/m): "))
    w2 = float(input(f"  Distributed load {i + 1} end value (kN/m): "))
    a = float(input(f"  Distributed load {i + 1} from x (m): "))
    b = float(input(f"  Distributed load {i + 1} to x (m): "))
    dist_loads.append((w1, w2, a, b))

# ---------- SOLVE ----------
beam = solve_beam(L, EI, support, point_loads, moments, dist_loads)
r = beam["reactions"]

print(f"Ay = {r['Ay']:.2f} kN")
if support == "Simply supported":
    print(f"By = {r['By']:.2f} kN")
else:
    print(f"Wall moment at A = {r['MA']:.2f} kNm")
print(f"C1 = {beam['C1']:.2f}")

xs = np.linspace(0, L, 2001)
ys = deflection(beam, xs)
i = int(np.argmax(np.abs(ys)))
print(f"Max deflection = {ys[i] * 1000:.2f} mm at x = {xs[i]:.2f} m")

x = float(input("Point on the beam (m): "))
print(f"Slope = {math.degrees(float(slope(beam, x))):.3f}°")
print(f"Deflection = {float(deflection(beam, x)) * 1000:.2f} mm")

# ---------- GRAPHS ----------
plot_everything(beam, point_loads, moments, dist_loads)
plt.show()








