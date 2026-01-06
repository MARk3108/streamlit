import pandas as pd

def analyze_city(df, city):
    df = df[df["city"] == city].sort_values("timestamp").copy()

    df["rolling_mean"] = df["temperature"].rolling(30).mean()

    stats = (
        df.groupby("season")["temperature"]
        .agg(["mean", "std"])
        .reset_index()
    )

    df = df.merge(stats, on="season", how="left")

    df["anomaly"] = (
        (df["temperature"] > df["mean"] + 2 * df["std"]) |
        (df["temperature"] < df["mean"] - 2 * df["std"])
    )

    return df, stats
