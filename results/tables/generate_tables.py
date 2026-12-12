import pandas as pd

df = pd.read_csv("results/experimental_results.csv")

tabla = df.groupby("algoritmo")[
    [
        "avg_waiting",
        "avg_turnaround",
        "avg_response",
        "context_switches"
    ]
].mean()

orden = [
    "FCFS",
    "SJF",
    "RR_Q2",
    "RR_Q4",
    "RR_Q8",
    "RR_Q10",
    "AdaptSched"
]

tabla = tabla.reindex(orden)

tabla.columns = [
    "Espera",
    "Retorno",
    "Respuesta",
    "Cambios de contexto"
]

tabla = tabla.round(2)

print("\nTABLA 2: RESULTADOS COMPARATIVOS\n")
print(tabla.to_string())

tabla.to_csv("results/tabla_02.csv")

print("\nTabla generada correctamente.")