# --- IMPORTS ---
import math
from typing import Literal, Tuple

# --- Helpers ---
def _check_inputs(S: float, K: float, T: float, r: float, q: float, sigma: float | None = None) -> None:
    """
    S = stock price, K = strike price, T = time to expiry (years), r = risk-free rate,
    q = continuous dividend yield, sigma = volatility
    """
    if S <= 0 or K <= 0:
        raise ValueError('S and K must be positive')
    if T <= 0:
        raise ValueError('T must be positive (years)')
    if sigma is not None and sigma <= 0:
        raise ValueError('sigma must be positive if provided')

def _norm_cdf(x: float) -> float:
    """standard normal CDF Φ(x) via error function"""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

def _norm_pdf(x: float) -> float:
    """standard normal PDF φ(x)"""
    return (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * x * x)

# --- COMPUTE D1 AND D2 ---
def d1_d2(S: float, K: float, T: float, r: float, q: float, sigma: float) -> Tuple[float, float]:
    """
      d1 = [ln(S/K) + (r - q + 0.5 σ^2) T] / (σ sqrt(T))
      d2 = d1 - σ sqrt(T)
    """
    _check_inputs(S, K, T, r, q, sigma)
    vsqrt = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / vsqrt
    d2 = d1 - vsqrt
    return d1, d2

# --- MAIN PRICING FUNCTION ---
def price(
    S: float, K: float, T: float, r: float, sigma: float,
    kind: Literal["call", "put"] = 'call',
    q: float = 0.0
) -> float:
    """
      call: C = S e^{-qT} Φ(d1) - K e^{-rT} Φ(d2)
      put : P = K e^{-rT} Φ(-d2) - S e^{-qT} Φ(-d1)
    """
    d1, d2 = d1_d2(S, K, T, r, q, sigma)
    discS = math.exp(-q * T)
    discK = math.exp(-r * T)
    if kind == 'call':
        return S * discS * _norm_cdf(d1) - K * discK * _norm_cdf(d2)
    elif kind == 'put':
        return K * discK * _norm_cdf(-d2) - S * discS * _norm_cdf(-d1)
    else:
        raise ValueError("kind must be 'call' or 'put'")

# --- GREEKS ---
def delta(
    S: float, K: float, T: float, r: float, sigma: float,
    kind: Literal["call", "put"] = 'call',
    q: float = 0.0
) -> float:
    """
    Delta - sensitivity to stock price with dividends
    """
    d1, _ = d1_d2(S, K, T, r, q, sigma)
    discS = math.exp(-q * T)
    if kind == 'call':
        return discS * _norm_cdf(d1)
    else:
        return -discS * _norm_cdf(-d1)

def gamma(S: float, K: float, T: float, r: float, sigma: float, q: float = 0.0) -> float:
    """
    Gamma - curvature wrt stock price with dividends
    """
    d1, _ = d1_d2(S, K, T, r, q, sigma)
    return math.exp(-q * T) * _norm_pdf(d1) / (S * sigma * math.sqrt(T))

def vega(S: float, K: float, T: float, r: float, sigma: float, q: float = 0.0) -> float:
    """
    Vega - sensitivity to volatility with dividends
    """
    d1, _ = d1_d2(S, K, T, r, q, sigma)
    return S * math.exp(-q * T) * _norm_pdf(d1) * math.sqrt(T)

def theta(
    S: float, K: float, T: float, r: float, sigma: float,
    kind: Literal["call", "put"] = 'call',
    q: float = 0.0
) -> float:
    """
    Theta - sensitivity to time with dividends
    """
    d1, d2 = d1_d2(S, K, T, r, q, sigma)
    discS = math.exp(-q * T)
    discK = math.exp(-r * T)
    decay = -(S * discS * _norm_pdf(d1) * sigma) / (2.0 * math.sqrt(T))
    if kind == 'call':
        carry_stock = q * S * discS * _norm_cdf(d1)
        carry_bond  = - r * K * discK * _norm_cdf(d2)
        return decay + carry_stock + carry_bond
    else:
        carry_stock = - q * S * discS * _norm_cdf(-d1)
        carry_bond  = + r * K * discK * _norm_cdf(-d2)
        return decay + carry_stock + carry_bond

def rho(
    S: float, K: float, T: float, r: float, sigma: float,
    kind: Literal["call", "put"] = 'call',
    q: float = 0.0
) -> float:
    """
    Rho - sensitivity to risk-free rate
    """
    _, d2 = d1_d2(S, K, T, r, q, sigma)
    discK = math.exp(-r * T)
    if kind == 'call':
        return K * T * discK * _norm_cdf(d2)
    else:
        return -K * T * discK * _norm_cdf(-d2)

# --- IMPLIED VOLATILITY ---
def implied_vol(
    price_mkt: float,
    S: float, K: float, T: float, r: float,
    kind: Literal["call","put"]='call',
    q: float = 0.0,
    low: float = 1e-6, high: float = 5.0, tol: float = 1e-8, maxiter: int = 100
) -> float:
    _check_inputs(S, K, T, r, q, None)
    if price_mkt <= 0:
        raise ValueError('market price must be positive')

    discS = math.exp(-q * T)
    discK = math.exp(-r * T)
    intrinsic = (S * discS - K * discK) if kind == "call" else (K * discK - S * discS)
    intrinsic = max(0.0, intrinsic)
    if price_mkt < intrinsic - 1e-12:
        raise ValueError('price below intrinsic - no valid implied volatility')

    def f(sig: float) -> float:
        return price(S, K, T, r, sig, kind, q) - price_mkt

    a, b = low, high
    fa, fb = f(a), f(b)

    for _ in range(60):
        if fa * fb < 0.0:
            break
        a = max(1e-12, a * 0.5)
        b = min(10.0, b * 1.5)
        fa, fb = f(a), f(b)
    else:
        raise RuntimeError('could not bracket a root for implied volatility')

    c, fc = a, fa
    d = e = b - a
    for _ in range(maxiter):
        if fb == 0.0:
            return max(b, 1e-12)
        if abs(fc) < abs(fb):
            a, b, c = b, c, b
            fa, fb, fc = fb, fc, fb
        tol1 = 2.0 * tol * max(1.0, abs(b))
        m = 0.5 * (c - b)
        if abs(m) <= tol1:
            return max(b, 1e-12)
        if abs(e) >= tol1 and abs(fa) > abs(fb):
            s = fb / fa
            if a == c:
                p = 2.0 * m * s
                q_ = 1.0 - s
            else:
                q1 = fa / fc
                r1 = fb / fc
                p = s * (2.0 * m * q1 * (q1 - r1) - (b - a) * (r1 - 1.0))
                q_ = (q1 - 1.0) * (r1 - 1.0) * (s - 1.0)
            if p > 0:
                q_ = -q_
            p = abs(p)
            accept = (2.0 * p < min(3.0 * m * q_ - abs(tol1 * q_), abs(e * q_)))
            if accept:
                e, d = d, p / q_
            else:
                e = m
                d = m
        else:
            e = m
            d = m

        a, fa = b, fb
        b = b + (d if abs(d) > tol1 else (tol1 if m > 0 else -tol1))
        fb = f(b)
        if (fb > 0) == (fc > 0):
            c, fc = a, fa
            e = d = b - a

    raise RuntimeError('implied_vol did not converge')
