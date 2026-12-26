import matplotlib.pyplot as plt
import pandas as pd

def plot_cumulative_performance(strategies):
    fig, ax = plt.subplots(figsize = (10,5))
    
    for name, returns in strategies.items():
        growth = (1 + returns).cumprod()
        dates = pd.to_datetime(growth.index)
        ax.plot(dates, growth, label = name)

    ax.set_title("Cumulative Portfolio Performance")
    ax.set_xlabel("Date")
    ax.set_ylabel("Growth of $1")
    
    ax.legend()
    ax.grid(alpha = 0.3)
    fig.tight_layout()
    plt.show()
