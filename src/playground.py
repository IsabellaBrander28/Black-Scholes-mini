# IMPORTS
from black_scholes import price, delta, gamma, vega, theta, rho, implied_vol

# PARAMETERS (NO DIVIDENDS)
S, K, T, r, sigma = 100, 100, 1, 0.01, 0.2

# NO DIVIDENDS BASELINE
c0 = price(S,K,T,r,sigma,'call', q=0.0)
p0 = price(S,K,T,r,sigma,'put' , q=0.0)

# GREEKS CHECK (NO DIVIDENDS)
print('Call price :', price(S, K, T, r, sigma, 'call'))
print('Put price  :', price(S, K, T, r, sigma, 'put'))
print('Delta call :', delta(S, K, T, r, sigma, 'call'))
print('Delta put  :', delta(S, K, T, r, sigma, 'put'))
print('Gamma      :', gamma(S, K, T, r, sigma))
print('Vega       :', vega(S, K, T, r, sigma))
print('Theta call :', theta(S, K, T, r, sigma, 'call'))
print('Rho call   :', rho(S, K, T, r, sigma, 'call'))

# IMPLIED VOLATILITY (NO DIVIDENDS)
S, K, T, r, kind = 100, 100, 1, 0.01, 'call'
true_sigma=0.2
c_mkt=price(S, K, T, r, true_sigma, kind)
iv= implied_vol(c_mkt, S, K, T, r, kind)
print('implied vol:',iv)

# ADDING DIVIDEND YIELD
q = 0.03
c1 = price(S,K,T,r,sigma,'call', q=q)
p1 = price(S,K,T,r,sigma,'put' , q=q)
print('call falls with q:', c0, '→', c1)
print('put rises with q :', p0, '→', p1)

# IMPLIED VOLATILITY WITH DIVIDENDS
iv = implied_vol(c1, S,K,T,r,'call', q=q)
print('round-trip implied vol:', iv)

# DELTA WITH DIVIDENDS
print('Delta call (q=0)  :', delta(S,K,T,r,sigma,'call', q=0.0))
print('Delta call (q=3%) :', delta(S,K,T,r,sigma,'call', q=q))
