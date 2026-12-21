"""Regenerate the HC3 coefficient figure from published aggregate estimates."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import t

ROOT = Path(__file__).resolve().parents[1]
table = pd.read_csv(ROOT / "results/robust_inference.csv", index_col=0)
labels = {
    "Political_stability": "Political stability",
    "ln_NMEB": "ln(NMEB)",
    "ln_Population": "ln(Population)",
    "sqrt_Arms": "√(Arms imports)",
    "Conflict": "Conflict",
    "Conflict_Arms": "Conflict × √(Arms imports)",
}
table = table.loc[list(labels)]
critical = t.ppf(.975, 113)
fig, ax = plt.subplots(figsize=(11.6, 5.55))
fig.patch.set_facecolor("white")
fig.subplots_adjust(left=.27, right=.80, top=.79, bottom=.19)
fig.text(.035,.94,"Selected model | HC3-robust coefficient estimates",fontsize=20,
         fontweight="bold",color="#1c3441")
fig.text(.035,.885,"95% confidence intervals  •  Box–Cox outcome  •  120 countries",
         fontsize=12,color="#49616c")
ax.axvline(0, color="#839096", lw=1.2, linestyle="--")
for i,(name,row) in enumerate(table.iterrows()):
    y = len(table)-1-i
    est, se, p = row["Estimate"], row["HC3 SE"], row["HC3 p"]
    significant = p < .05
    color = "#1e817e" if significant else "#657881"
    ax.errorbar(est,y,xerr=critical*se,fmt="o",color=color,
                markersize=8,markerfacecolor=color if significant else "white",
                markeredgewidth=1.6,elinewidth=2,capsize=4)
    if p < .001:
        label = "p < 0.001"
    else:
        label = f"p = {p:.3f}"
    ax.text(1.04,y,label,transform=ax.get_yaxis_transform(),va="center",
            fontsize=11,color=color,fontweight="bold" if significant else "normal")
ax.set_yticks(range(len(table)), list(labels.values())[::-1],fontsize=11)
ax.set_ylim(-.6,len(table)-.4)
ax.set_xlabel("Coefficient estimate (transformed outcome scale)",fontsize=11,labelpad=10)
ax.set_axisbelow(True)
ax.grid(axis="x",alpha=.16)
ax.tick_params(axis="both",length=0,pad=8)
for spine in ax.spines.values(): spine.set_visible(False)
fig.text(.035,.075,"Filled marker: HC3 p < 0.05. Hollow marker: HC3 p ≥ 0.05. Intercept omitted.",
         fontsize=10,color="#49616c")
fig.text(.035,.035,"Intervals use t(113); coefficients have different predictor units and are not directly comparable in magnitude.",
         fontsize=9.5,color="#49616c")
out=ROOT/"figures"/"robust_coefficients.png"
fig.savefig(out,dpi=220,bbox_inches="tight",pad_inches=.18)
plt.close(fig)
print(out)
