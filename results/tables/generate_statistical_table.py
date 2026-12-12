import pandas as pd

df = pd.read_csv(
    "results/statistics/adaptsched_vs_rr4.csv"
)

tabla = df.groupby("metric").agg(
    Comparaciones=("significant", "size"),
    Significativas=("significant", "sum"),
    Favorables=("conclusion",
                lambda x: (x == "Favorece AdaptSched").sum()),
    Desfavorables=("conclusion",
                   lambda x: (x == "Favorece referencia").sum()),
    Efecto_mediano=("effect_size", "median")
)

tabla["No_significativas"] = (
    tabla["Comparaciones"] - tabla["Significativas"]
)

tabla = tabla.round(3)

print(tabla.to_string())

tabla.to_csv("results/tabla_03_estadistica.csv")