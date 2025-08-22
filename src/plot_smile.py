# --- IMPORTS ---
import math
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from black_scholes import implied_vol

# --- LOAD DATA ---
root=Path(__file__).resolve().parents[1]
csv_path=root/'data'/'synthetic_option_chain.csv'
df=pd.read_csv(csv_path)

# --- COMPUTE IMPLIED VOLATILITY FOR EACH ROW ---
def row_iv(row):
    return implied_vol(
        price_mkt=float(row['price']),
        S=float(row['S']),
        K=float(row['K']),
        T=float(row['T']),
        r=float(row['r']),
        kind='call',
        q=float(row['q'])
    )
df['implied_vol']=df.apply(row_iv, axis=1)

# --- PLOT IV VS STRIKE ---
plt.figure()
plt.plot(df['K'], df['implied_vol'], marker='o')
plt.xlabel('Strike (K)')
plt.ylabel('Implied Volatility')
plt.title('Volatility Smile (from Synthetic Prices)')
plt.grid(True)
plt.tight_layout()

# --- SAVE PLOT NEXT TO THE DATA ---
out_png=root/'data'/'vol_smile.png'
plt.savefig(out_png, dpi=160)
print(f'Saved {out_png}')