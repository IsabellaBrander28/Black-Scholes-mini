# src/black_scholes.py

# imports
import math
from typing import Literal, Tuple

# --- input validation helper ---
def _check_inputs(S: float, K: float, T: float, r: float, sigma: float):
    """
    ensure inputs are valid
    S = stock price, K = strike, T = time to expiry (years), r = risk_free rate, sigma = volatility
    """
    if S<=0 or K<=0:
        raise ValueError ('S and K must be positive.')
    if T<=0:
        raise ValueError ('T must be positive (years).')
    if sigma<=0:
        raise ValueError ('sigma must be positive.')

# --- normal distribution helper ---
def norm_cdf(x: float)->float:
    """
    standard normal cdf
    uses error function (erf)
    """
    # Φ(x) = 0.5 * [1 + erf(x / √2)]
    return 0.5*(1.0+math.erf(x/math.sqrt(2.0)))

def norm_pdf(x: float)->float:
    """
    standard normal pdf
    """
    return (1.0/ math.sqrt(2.0*math.pi))*math.exp(-0.5*x*x)

# --- compute d1 and d2 ---
def d1_d2(S: float, K: float, T: float, r: float, sigma: float)->Tuple[float, float]:
    """ compute d1 and d2 for the Black-Scholes formula (no dividends) """
    _check_inputs(S,K,T,r,sigma)
    vsqrt=sigma*math.sqrt(T)
    d1=(math.log(S/K)+(r+0.5*sigma*sigma)*T)/vsqrt
    d2=d1-vsqrt
    return d1, d2

# --- main pricing function ---
def price(S: float, K: float, T: float, r:float, sigma: float,
          kind:Literal['call', 'put']='call')-> float:
    """
    price a European call/put option using Black-Scholes
    kind= 'call' or 'put'
    """
    d1, d2 = d1_d2(S,K,T,r,sigma)
    if kind=='call':
        # formula: C = SΦ(d1) − K e^(−rT) Φ(d2)
        return S*norm_cdf(d1)-K*math.exp(-r*T)*norm_cdf(d2)
    elif kind=='put':
        # Formula: P = K e^(−rT) Φ(−d2) − S Φ(−d1)
        return K*math.exp(-r*T)*norm_cdf(-d2)-S*norm_cdf(-d1)
    else:
        raise ValueError("kind must be either 'call' or 'put'")

# --- Greeks ---
def delta(S: float,K: float,T: float,r: float,sigma: float,
          kind: Literal['call', ' put']='call') -> float:
    """
    Delta: how much option price changes if stock price changes by 1
    """
    d1, _ = d1_d2(S, K, T, r, sigma)
    if kind=='call':
        return norm_cdf(d1)
    else:
        return -norm_cdf(-d1)

def gamma(S: float,K: float,T: float,r: float,sigma: float)->float:
    """
    Gamma: how much delta changes if stock moves by 1
    """
    d1, _ = d1_d2(S, K, T, r, sigma)
    return norm_pdf(d1)/(S*sigma*math.sqrt(T))

def vega(S: float,K: float,T: float,r: float,sigma: float)->float:
    """
    Vega: sensitivity of option price to volatility
    """
    d1,_=d1_d2(S, K, T, r, sigma)
    return S*norm_pdf(d1)*math.sqrt(T)

def theta(S: float,K: float,T: float,r: float,sigma: float,kind: Literal['call', 'put'] = 'call')->float:
    """
    Theta: sensitivity of time
    """
    d1, d2 = d1_d2(S, K, T, r, sigma)
    decay = -(S*norm_pdf(d1)*sigma)/(2.0*math.sqrt(T))
    if kind =='call':
        carry= -r*K*math.exp(-r*T)*norm_cdf(d2)
        return decay + carry
    else:
        carry=+r*K*math.exp(-r*T)*norm_cdf(-d2)
        return decay + carry

def rho(S: float,K: float,T: float,r: float,sigma: float, kind: Literal['call','put']='call')->float:
    """
    Rho: sensitivity of the risk-free rate
    """
    _,d2=d1_d2(S, K, T, r, sigma)
    disc=math.exp(-r*T)
    if kind=='call':
        return K*T*disc*norm_cdf(d2)
    else:
        return -K*T*disc*norm_cdf(-d2)
