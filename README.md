# 📈 Black-Scholes & Monte Carlo Option Pricer

🎓 **Engineering & Applied Economics Student** at **ESTP Paris** & **Paris Dauphine-PSL**  
🚀 Quantitative Finance Project | Focus: Derivatives Pricing, Market Greeks & Volatility Surface

🌐 **Live Demo:** [black-scholes-pricer-leopaullegeay.streamlit.app](https://black-scholes-pricer-leopaullegeay.streamlit.app)
---

## 🌟 Key Features
- **Pricing Engine:** Closed-form Black-Scholes-Merton model & Monte Carlo simulation with Geometric Brownian Motion (GBM).
- **Greeks Suite:** Analytical and numerical calculation of Delta, Gamma, Vega, Theta, and Rho.
- **Interactive Dashboard:** Live Web Application powered by Streamlit for risk scenario visualization.

## 📐 Mathematical Overview
### Black-Scholes Formula
$$C = S_0 N(d_1) - K e^{-r T} N(d_2)$$
$$d_1 = \frac{\ln(S_0 / K) + (r + \frac{\sigma^2}{2})T}{\sigma \sqrt{T}}, \quad d_2 = d_1 - \sigma \sqrt{T}$$

## 💻 Tech Stack
- **Language:** Python 3.10+
- **Libraries:** NumPy, SciPy, Pandas, Plotly, Streamlit
