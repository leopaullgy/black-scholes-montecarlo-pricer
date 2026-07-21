import streamlit as st
import numpy as np
import plotly.graph_objects as go
from scipy.stats import norm

# Configuration de la page Streamlit
st.set_page_config(page_title="Options Pricer & Greeks", layout="wide")

st.title("📈 Black-Scholes Option Pricer & Greeks Dashboard")
st.markdown("Developed by **ESTP Paris & Paris Dauphine-PSL** Student")

# --- SIDEBAR : PARAMÈTRES DU MARCHÉ ---
st.sidebar.header("Market Parameters")
S0 = st.sidebar.number_input("Underlying Price (S0)", value=100.0, step=1.0)
K = st.sidebar.number_input("Strike Price (K)", value=100.0, step=1.0)
T = st.sidebar.slider("Maturity T (Years)", min_value=0.1, max_value=3.0, value=1.0, step=0.1)
r = st.sidebar.slider("Risk-Free Rate r (%)", min_value=0.0, max_value=10.0, value=5.0, step=0.25) / 100
sigma = st.sidebar.slider("Volatility σ (%)", min_value=5.0, max_value=100.0, value=20.0, step=1.0) / 100
option_type = st.sidebar.selectbox("Option Type", ["Call", "Put"])

# --- FONCTIONS MATHÉMATIQUES ---
def bs_price(S, K, T, r, sigma, opt_type):
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    if opt_type == "Call":
        return S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2), d1, d2
    else:
        return K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1), d1, d2

price, d1, d2 = bs_price(S0, K, T, r, sigma, option_type)

# Calcul des Grecques
delta = norm.cdf(d1) if option_type == "Call" else norm.cdf(d1) - 1
gamma = norm.pdf(d1) / (S0 * sigma * np.sqrt(T))
vega = (S0 * norm.pdf(d1) * np.sqrt(T)) / 100

# --- AFFICHAGE DES RÉSULTATS (KPIs) ---
st.subheader(f"Option Valuation ({option_type})")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Black-Scholes Price", f"${price:.2f}")
col2.metric("Delta (Δ)", f"{delta:.4f}")
col3.metric("Gamma (Γ)", f"{gamma:.4f}")
col4.metric("Vega (V)", f"{vega:.4f}")

# --- GRAPHIQUE INTERACTIF PLOTLY ---
st.subheader("Price Profile vs Underlying Price")
S_range = np.linspace(S0 * 0.5, S0 * 1.5, 100)
prices = [bs_price(s, K, T, r, sigma, option_type)[0] for s in S_range]

fig = go.Figure()
fig.add_trace(go.Scatter(x=S_range, y=prices, mode='lines', name=f'{option_type} Price', line=dict(color='blue', width=3)))
fig.add_vline(x=S0, line_dash="dash", line_color="red", annotation_text="Current Spot Price")
fig.update_layout(xaxis_title="Underlying Price (S)", yaxis_title="Option Price ($)", template="plotly_white")

st.plotly_chart(fig, use_container_width=True)
