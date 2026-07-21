import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from scipy.stats import norm

# Configuration de la page Streamlit
st.set_page_config(page_title="Quant Option Analytics", layout="wide")

st.title("📈 Advanced Options Pricing & Risk Analytics Engine")
st.caption("Developed by Léo-Paul Legeay, **ESTP Paris & Paris Dauphine-PSL** Student and candidate for first year of master 203 | Black-Scholes & Monte Carlo Engine")

# --- SIDEBAR : PARAMÈTRES DU MARCHÉ ---
st.sidebar.header("🕹️ Market Inputs")
S0 = st.sidebar.number_input("Underlying Price ($S_0$)", value=100.0, step=1.0)
K = st.sidebar.number_input("Strike Price ($K$)", value=100.0, step=1.0)
T = st.sidebar.slider("Maturity $T$ (Years)", min_value=0.05, max_value=3.0, value=1.0, step=0.05)
r = st.sidebar.slider("Risk-Free Rate $r$ (%)", min_value=0.0, max_value=15.0, value=5.0, step=0.25) / 100
sigma = st.sidebar.slider("Implied Volatility $\sigma$ (%)", min_value=5.0, max_value=120.0, value=20.0, step=1.0) / 100

# --- FONCTIONS BLACK-SCHOLES & GRECQUES ---
def bs_analytics(S, K, T, r, sigma):
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    # Prix
    call_price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    put_price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    
    # Grecques
    gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
    vega = (S * norm.pdf(d1) * np.sqrt(T)) / 100
    
    # Call Greeks
    call_delta = norm.cdf(d1)
    call_theta = (- (S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) - r * K * np.exp(-r * T) * norm.cdf(d2)) / 365
    call_rho = (K * T * np.exp(-r * T) * norm.cdf(d2)) / 100
    
    # Put Greeks
    put_delta = norm.cdf(d1) - 1
    put_theta = (- (S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) + r * K * np.exp(-r * T) * norm.cdf(-d2)) / 365
    put_rho = (-K * T * np.exp(-r * T) * norm.cdf(-d2)) / 100
    
    return {
        "Call": [call_price, call_delta, gamma, vega, call_theta, call_rho],
        "Put": [put_price, put_delta, gamma, vega, put_theta, put_rho]
    }

metrics = bs_analytics(S0, K, T, r, sigma)
df_metrics = pd.DataFrame(metrics, index=["Price ($)", "Delta (Δ)", "Gamma (Γ)", "Vega (V)", "Theta (Θ / day)", "Rho (ρ)"])

# --- TABLEAU ET KPIS ---
st.subheader("📊 Option Valuation & Greeks Summary")
st.dataframe(df_metrics.style.format("{:.4f}").highlight_max(axis=1, color="#e6f2ff"), use_container_width=True)

st.markdown("---")

# --- ONGLETS : ANANLYTICS DÉTAILLÉS ---
tab1, tab2, tab3 = st.tabs(["📈 Greeks Profiles", "🎲 Monte Carlo Simulation", "🧊 3D Volatility Surface"])

# --- TAB 1 : DYNAMIQUE DES GRECQUES ---
with tab1:
    st.subheader("Greeks Sensitivity Analysis vs Underlying Price")
    greek_choice = st.selectbox("Select Greek to Plot", ["Delta", "Gamma", "Vega", "Theta", "Rho"])
    
    S_range = np.linspace(S0 * 0.4, S0 * 1.6, 150)
    greeks_data = [bs_analytics(s, K, T, r, sigma) for s in S_range]
    
    greek_idx = {"Delta": 1, "Gamma": 2, "Vega": 3, "Theta": 4, "Rho": 5}[greek_choice]
    call_vals = [g["Call"][greek_idx] for g in greeks_data]
    put_vals = [g["Put"][greek_idx] for g in greeks_data]
    
    fig_greek = go.Figure()
    fig_greek.add_trace(go.Scatter(x=S_range, y=call_vals, name=f"Call {greek_choice}", line=dict(color="green", width=3)))
    fig_greek.add_trace(go.Scatter(x=S_range, y=put_vals, name=f"Put {greek_choice}", line=dict(color="red", width=3)))
    fig_greek.add_vline(x=S0, line_dash="dash", line_color="blue", annotation_text="Spot Price")
    fig_greek.update_layout(xaxis_title="Underlying Price ($S$)", yaxis_title=greek_choice, template="plotly_white")
    st.plotly_chart(fig_greek, use_container_width=True)

# --- TAB 2 : SIMULATION MONTE CARLO ---
with tab2:
    st.subheader("Geometric Brownian Motion (GBM) Price Paths")
    col_mc1, col_mc2 = st.columns(2)
    n_sims = col_mc1.slider("Number of Simulations", 50, 1000, 200, step=50)
    n_steps = col_mc2.slider("Time Steps", 50, 252, 100, step=10)
    
    dt = T / n_steps
    stoch_paths = np.zeros((n_steps + 1, n_sims))
    stoch_paths[0] = S0
    
    for t in range(1, n_steps + 1):
        Z = np.random.standard_normal(n_sims)
        stoch_paths[t] = stoch_paths[t-1] * np.exp((r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z)
        
    fig_mc = go.Figure()
    for i in range(min(n_sims, 100)): # Affiche max 100 lignes pour fluidité
        fig_mc.add_trace(go.Scatter(y=stoch_paths[:, i], mode='lines', line=dict(width=1), opacity=0.3, showlegend=False))
    fig_mc.update_layout(xaxis_title="Time Steps", yaxis_title="Price ($)", template="plotly_white")
    st.plotly_chart(fig_mc, use_container_width=True)

# --- TAB 3 : SURFACE 3D ---
with tab3:
    st.subheader("3D Call Option Pricing Surface")
    S_mesh, K_mesh = np.meshgrid(np.linspace(S0*0.5, S0*1.5, 30), np.linspace(K*0.5, K*1.5, 30))
    
    # Pricing matrix
    d1_m = (np.log(S_mesh / K_mesh) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2_m = d1_m - sigma * np.sqrt(T)
    Z_price = S_mesh * norm.cdf(d1_m) - K_mesh * np.exp(-r * T) * norm.cdf(d2_m)
    
    fig_3d = go.Figure(data=[go.Surface(z=Z_price, x=S_mesh, y=K_mesh, colorscale='Viridis')])
    fig_3d.update_layout(scene=dict(xaxis_title='Spot Price', yaxis_title='Strike Price', zaxis_title='Call Price'),
                         width=800, height=600)
    st.plotly_chart(fig_3d, use_container_width=True)
