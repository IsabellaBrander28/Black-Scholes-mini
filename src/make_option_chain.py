# --- IMPORTS ---
import csv
import math
from pathlib import Path
from black_scholes import price

# --- CONTRACT SETUP (CAN EDIT) ---
S = 100.0
r = 0.01
q = 0.03
T = 0.5
strikes = list(range(70, 131, 5))

# --- DEFINE A SIMPLE 'TRUE' SMILE (VOL LOWEST AT-THE-MONEY, HIGHER IN WINGS) ---
def true_sigma (K:float)->float:
    m= K/S
    base= 0.18+0.12*(m-1.0)**2
    return max (0.08, base)

# --- COMPUTE CALL PRICES ---
rows=[]
for K in strikes:
    sig=true_sigma(K)
    c=price(S, K, T, r, sig, kind='call', q=q)
    rows.append({'S': S, 'K': K, 'T': T, 'r': r, 'q': q, 'price': c, 'true_sigma': sig})

# --- SAVE CSV TO DATA ---
out_dir=Path(__file__).resolve().parents[1]/'data'
out_dir.mkdir(parents=True, exist_ok=True)
out_csv=out_dir/'synthetic_option_chain.csv'

with out_csv.open('w', newline='') as f:
    writer=csv.DictWriter(f, fieldnames=['S','K','T','r','q','price','true_sigma'])
    writer.writeheader()
    writer.writerows(rows)

print(f'saved {out_csv}')
