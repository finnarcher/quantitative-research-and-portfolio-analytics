import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from src.pricing.native import bond_analytics, bond_price


def bond_stress_test(maturity_years, shocks_bps, face = 1000, coupon = 0.04, base_yield = 0.04, frequency = 2):
    periods = maturity_years * frequency
    base = bond_analytics(face, coupon, base_yield, periods, frequency)
    records = []

    for shock_bps in shocks_bps:
        shock = shock_bps / 10000
        shocked_price = bond_price(face, coupon, base_yield + shock, periods, frequency)
        exact = shocked_price / base.price - 1
        duration = -base.modified_duration * shock
        duration_convexity = (duration + 0.5 * base.convexity * shock**2)
        records.append({
            "shock_bps": shock_bps,
            "exact": exact,
            "duration": duration,
            "duration_convexity": duration_convexity
        })

    return pd.DataFrame(records)

if __name__ == "__main__":
    shocks = [-200, -100, -50, 0, 50, 100, 200]
    bonds = {"Intermediate-term (8 years)": 8, "Long-term (25 years)": 25}
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    tables = []

    for ax, (name, maturity) in zip(axes, bonds.items()):
        results = bond_stress_test(maturity, shocks)
        results["bond"] = name
        tables.append(results)
        ax.plot(
            results["shock_bps"],
            results["exact"] * 100,
            label="Exact repricing",
            marker="o"
        )
        ax.plot(
            results["shock_bps"],
            results["duration"] * 100,
            label="Duration",
            linestyle="--"
        )
        ax.plot(
            results["shock_bps"],
            results["duration_convexity"] * 100,
            label="Duration + convexity",
            linestyle=":"
        )
        ax.set_title(name)
        ax.set_xlabel("Yield shock (basis points)")
        ax.set_ylabel("Price change (%)")
        ax.legend()
        ax.grid(alpha=0.3)

    fig.tight_layout()
    output_dir = Path(__file__).resolve().parents[2] / "results"
    output_dir.mkdir(exist_ok = True)
    fig.savefig(output_dir / "bond_stress.png", dpi = 200)
    combined = pd.concat(tables, ignore_index = True)
    combined.to_csv(output_dir / "bond_stress.csv", index = False)
    print(combined.round(4).to_string(index = False))

    plt.show()