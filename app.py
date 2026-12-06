import math
import numpy as np
import pandas as pd
import streamlit as st
from beam_solver import solve_beam, slope, deflection
from beam_drawing import plot_everything

st.set_page_config(page_title="Beam Deflection Simulator", layout="wide")
st.title("Beam Deflection Simulator")
st.caption("Loads: positive = downward. Moments: positive = clockwise. Deflection: negative = downward.")

# ---------- Sidebar: the beam ----------
st.sidebar.header("Beam")
support = st.sidebar.radio("Support type", ["Simply supported", "Cantilever"])
L = st.sidebar.number_input("Length L (m)", min_value=0.1, value=6.0, step=0.5)
E = st.sidebar.number_input("E (GPa)", min_value=0.1, value=200.0)
I = st.sidebar.number_input("I (× 10⁻⁶ m⁴)", min_value=0.001, value=8.0)
EI = E * I    # comes out in kNm²
st.sidebar.write(f"EI = {EI:g} kNm²")

# ---------- Loads: one table per type ----------
st.subheader("Loads")
tab_p, tab_m, tab_d = st.tabs(["Point loads", "Moments", "Distributed loads"])
with tab_p:
    pl_table = st.data_editor(pd.DataFrame({"P (kN)": [12.0, 6.0], "x (m)": [2.0, 4.0]}),
                              num_rows="dynamic", key="pl")
with tab_m:
    mo_table = st.data_editor(pd.DataFrame({"M (kNm)": pd.Series(dtype=float),
                                            "x (m)": pd.Series(dtype=float)}),
                              num_rows="dynamic", key="mo")
with tab_d:
    dl_table = st.data_editor(pd.DataFrame({"w start (kN/m)": pd.Series(dtype=float),
                                            "w end (kN/m)": pd.Series(dtype=float),
                                            "from x (m)": pd.Series(dtype=float),
                                            "to x (m)": pd.Series(dtype=float)}),
                              num_rows="dynamic", key="dl")

point_loads = [tuple(map(float, r)) for r in pl_table.dropna().itertuples(index=False)]
moments = [tuple(map(float, r)) for r in mo_table.dropna().itertuples(index=False)]
dist_loads = [tuple(map(float, r)) for r in dl_table.dropna().itertuples(index=False)]

# ---------- Solve and show results ----------
beam = solve_beam(L, EI, support, point_loads, moments, dist_loads)
r = beam["reactions"]
xs = np.linspace(0, L, 2001)
ys = deflection(beam, xs)
i = int(np.argmax(np.abs(ys)))

st.subheader("Results")
c1, c2, c3 = st.columns(3)
c1.metric("Reaction at A", f"{r['Ay']:.2f} kN")
if support == "Simply supported":
    c2.metric("Reaction at B", f"{r['By']:.2f} kN")
else:
    c2.metric("Wall moment at A", f"{r['MA']:.2f} kNm")
c3.metric("Max deflection", f"{ys[i] * 1000:.2f} mm", f"at x = {xs[i]:.2f} m", delta_color="off")

x_q = st.slider("Pick a point x (m)", 0.0, float(L), float(L) / 2)
q1, q2 = st.columns(2)
q1.metric("Slope", f"{math.degrees(float(slope(beam, x_q))):.3f}°")
q2.metric("Deflection", f"{float(deflection(beam, x_q)) * 1000:.2f} mm")

st.pyplot(plot_everything(beam, point_loads, moments, dist_loads))