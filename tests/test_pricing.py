# --- RUN USING """pytest -q""" ---

# --- IMPORTS ---
import math
import pytest
from black_scholes import price, implied_vol, delta

# --- PARAMETERS ---
S, K, T, r, sigma = 100.0, 100.0, 1.0, 0.01, 0.20

# --- TEST PUT AND CALL PARITY WITH DIVIDENDS ---
@pytest.mark.parametrize("q", [0.0, 0.03])
def test_put_call_parity_with_dividends(q):
    c = price(S, K, T, r, sigma, "call", q=q)
    p = price(S, K, T, r, sigma, "put",  q=q)
    lhs = c + K * math.exp(-r * T)
    rhs = p + S * math.exp(-q * T)
    assert abs(lhs - rhs) < 1e-10
# --- TEST MONOTONICITY OF CALL ---
@pytest.mark.parametrize("q", [0.0, 0.03])
def test_monotonicity_call_in_S(q):
    c_low  = price(99,  K, T, r, sigma, "call", q=q)
    c_high = price(101, K, T, r, sigma, "call", q=q)
    assert c_high > c_low
# --- TEST IMPLIED VOLATILITY ---
@pytest.mark.parametrize("kind,q", [("call", 0.0), ("call", 0.03), ("put", 0.0), ("put", 0.03)])
def test_implied_vol_roundtrip(kind, q):
    mkt = price(S, K, T, r, sigma, kind, q=q)
    iv  = implied_vol(mkt, S, K, T, r, kind, q=q)
    assert abs(iv - sigma) < 1e-6
# --- TEST DIVIDENDS EFFECT ON CALL AND PUT VALUES ---
def test_dividends_shift_call_put_values():
    c0 = price(S, K, T, r, sigma, "call", q=0.0)
    p0 = price(S, K, T, r, sigma, "put",  q=0.0)
    q  = 0.03
    c1 = price(S, K, T, r, sigma, "call", q=q)
    p1 = price(S, K, T, r, sigma, "put",  q=q)
    assert c1 < c0
    assert p1 > p0
# --- TEST DELTA WITH AND WITHOUT DIVIDENDS ---
def test_delta_scales_with_dividends():
    d0 = delta(S, K, T, r, sigma, "call", q=0.0)
    d1 = delta(S, K, T, r, sigma, "call", q=0.03)
    assert d1 < d0