# --- BLACK-SCHOLES OPTION PRICING (MINI PROJECT) ---
A Python implementation of the **Black–Scholes–Merton model** for European options,
extended with **continuous dividend yield**.  

This mini project demonstrates:  
- Pricing functions for **calls and puts**  
- Calculation of **Greeks** (Δ, Γ, vega, Θ, ρ)  
- **Implied volatility solver** (Brent-style root finding, no external dependencies)  
- Generation of a **synthetic option chain** and recovery of the **volatility smile** from market prices  
- Clean, testable, and reproducible codebase suitable for further extension  

---

## 📈 EXAMPLE: VOLATILITY SMILE
Synthetic chain with S=100, T=0.5, r=1%, q=3%.  
True volatility was specified as a parabola (lowest at-the-money, higher in the wings).  
By inverting option prices we recover the same **volatility smile**:

![Volatility Smile](data/vol_smile.png)

---

## 🚀 QUICK START
Clone and set up:
```bash
git clone https://github.com/IsabellaBrander28/Black-Scholes-mini.git
cd Black-Scholes-mini
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
Generate a synthetic option chain and plot the smile:
```
python src/make_option_chain.py
python src/plot_smile.py
```
Run tests:
```
pytest -q
```

## 🛠️ FEATURES
- Pricing:
```python
from black_scholes import price
price(S=100, K=100, T=1, r=0.01, sigma=0.2, kind="call", q=0.03)
```
- Greeks:
```
from black_scholes import delta, gamma, vega, theta, rho
delta(100, 100, 1, 0.01, 0.2, kind="call", q=0.03)
```

- Implied Volatility:
```
from black_scholes import implied_vol
implied_vol(price_mkt=8.43, S=100, K=100, T=1, r=0.01, kind="call", q=0.03)
```

## 📚 Learning Outcomes
This project helped me:
- Implement a core financial model from quantitative finance in Python
- Explore the impact of dividends on option valuation and Greeks
- Understand how implied volatility is extracted from market prices
- Practice writing unit-tested, documented, and reproducible research code

## 🔍 TECH STACK
Python 3.11+
pandas, matplotlib (data & plotting)
pytest (testing)

## 📄 LICENSE
MIT License. Free to use, adapt, and extend.

## 👩‍💻 AUTHOR
Built by Isabella Brander 
📧 Email: isabellambrander@gmail.com  
💼 LinkedIn: https://www.linkedin.com/in/isabellabrander/ 
🐙 GitHub: https://github.com/IsabellaBrander28





