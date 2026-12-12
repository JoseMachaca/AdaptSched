# AdaptSched

**Planificación de CPU con quantum adaptativo basado en la mediana de las ráfagas restantes.**

Proyecto académico del curso de Sistemas Operativos — Universidad Nacional de San Cristóbal de Huamanga (UNSCH), Ayacucho, Perú.

## Descripción

AdaptSched es un simulador experimental en Python que compara una variante de Round Robin con quantum adaptativo frente a algoritmos clásicos de planificación de CPU. Su objetivo es evaluar la reducción de cambios de contexto y su impacto sobre los tiempos de espera, retorno y respuesta.

## Algoritmos implementados

| Algoritmo | Política |
|---|---|
| FCFS | Orden de llegada |
| SJF | Ráfaga más corta, no expropiativo |
| RR_Q2 | Round Robin, quantum 2 |
| RR_Q4 | Round Robin, quantum 4 |
| RR_Q8 | Round Robin, quantum 8 |
| RR_Q10 | Round Robin, quantum 10 |
| AdaptSched | Round Robin con quantum adaptativo |

## Algoritmo propuesto

En cada despacho se calcula la mediana de los tiempos restantes de los procesos preparados y se limita el quantum al intervalo [2, 10]. Se conserva el orden FIFO de la cola de preparados.

$$Q_t = \min(Q_{max}, \max(Q_{min}, \lceil \operatorname{mediana}(R_t) \rceil))$$

La propuesta no pretende ser el primer algoritmo Round Robin basado en la mediana, sino evaluar una variante sencilla, acotada y reproducible.

## Arquitectura

```text
AdaptSched/
├── main.py
├── schedulers.py
├── metrics.py
├── workloads.py
├── experiments.py
├── visualization.py
├── statistical_analysis.py
├── tests/
├── results/
│   ├── experimental_results.csv
│   ├── summary_results.csv
│   ├── figures/
│   └── statistics/
├── requirements.txt
├── .gitignore
└── README.md
```

| Módulo | Responsabilidad |
|---|---|
| `main.py` | Interfaz de consola e integración |
| `schedulers.py` | Algoritmos de planificación |
| `metrics.py` | Cálculo de indicadores |
| `workloads.py` | Generación reproducible de cargas |
| `experiments.py` | Automatización de experimentos |
| `visualization.py` | Generación de gráficos |
| `statistical_analysis.py` | Comparaciones estadísticas pareadas |
| `tests/` | Pruebas del software |

## Instalación

Requisitos: Python 3, Git (opcional para obtener el código) y las dependencias NumPy, Pandas, Matplotlib y SciPy.

Descarga o clona este repositorio y abre una terminal en su carpeta raíz. En Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si no puedes activar el entorno, puedes ejecutar directamente `.\.venv\Scripts\python.exe` en lugar de `python`.

## Ejecución

```powershell
python main.py
```

Selecciona la opción 6 para ejecutar el flujo experimental completo, o ejecuta los módulos individualmente:

```powershell
python experiments.py
python visualization.py
python statistical_analysis.py
```

## Pruebas

```powershell
python -m unittest discover -s tests -v
python -m tests.test_schedulers
```

El segundo comando permite ejecutar también las comprobaciones del planificador si están implementadas como un script independiente.

## Diseño experimental

| Escenario | Ráfagas (unidades de tiempo) | Llegadas |
|---|---|---|
| Homogéneo | 8–12 | Simultáneas |
| Heterogéneo | 1–50 | Simultáneas |
| Bimodal | 1–5 o 30–50, con igual probabilidad | Simultáneas |
| Escalonado | 1–50 | Intervalos de 1–5 |
| Saturación sintética | 20–60 | Simultáneas |

- Tamaños: 10, 50, 100 y 200 procesos.
- Repeticiones: 30 semillas (0–29).
- Configuraciones: 7.
- Total previsto: 600 cargas y 4200 simulaciones.
- Cada configuración recibe la misma carga dentro de cada combinación de escenario, tamaño y semilla.

## Métricas

- Tiempo promedio de espera, retorno y respuesta.
- Cambios de contexto entre segmentos contiguos de procesos diferentes.
- Throughput, utilización de CPU y tiempo total simulado.
- Tiempo de ejecución del simulador en Python (no equivale al tiempo simulado de CPU).

## Análisis estadístico

Se comparan AdaptSched y las cuatro configuraciones de Round Robin mediante Wilcoxon bilateral pareada por semilla, separando escenarios y tamaños. Se aplica corrección global de Holm a las 320 comparaciones previstas, con nivel de significancia de 0.05. Se calcula el efecto biserial de rangos, la reducción porcentual y los intervalos t del 95 % para la diferencia media (sin ajuste por multiplicidad).

Un porcentaje de reducción positivo favorece a AdaptSched en las métricas de costo. Una diferencia no significativa no demuestra equivalencia.

## Resultados y reproducibilidad

Los siguientes archivos se generan al ejecutar el flujo experimental:

- `results/experimental_results.csv`: registros individuales.
- `results/summary_results.csv`: estadísticas agrupadas.
- `results/statistics/descriptive_statistics.csv`: estadísticas descriptivas.
- `results/statistics/paired_comparisons.csv`: comparaciones pareadas.
- `results/statistics/adaptsched_vs_rr4.csv`: comparación de referencia.

Los gráficos se guardan en `results/figures/`:

| Archivo | Contenido |
|---|---|
| `01_waiting_time.png` | Espera promedio |
| `02_response_time.png` | Respuesta promedio |
| `03_turnaround_time.png` | Retorno promedio |
| `04_context_switches.png` | Cambios de contexto |
| `05_scalability.png` | Escalabilidad |
| `06_boxplot.png` | Distribución de resultados |
| `07_heatmap.png` | Reducción de cambios de contexto frente a RR_Q4 |
| `08_gantt.png` | Ejemplo ilustrativo de planificación |

Los resultados definitivos deben obtenerse de los CSV de esta implementación. No se atribuyen a este repositorio cifras de replicaciones independientes sin validarlas.

## Limitaciones

- Simulación de un único procesador con conocimiento previo de las ráfagas.
- No modela E/S, bloqueos ni costo temporal de cambios de contexto.
- La reducción de cambios de contexto no implica automáticamente mayor throughput.
- La saturación es sintética y no representa una medición de hardware real.
- No constituye una implementación en el kernel de un sistema operativo.

## Artículo científico

*AdaptSched: diseño y evaluación experimental de un algoritmo de planificación de CPU con quantum adaptativo basado en la mediana de los tiempos de ejecución restantes.*

Trabajo académico elaborado bajo las normas APA, séptima edición.

## Autores

Integrantes del proyecto AdaptSched: Machaca Mejia Josse Luis
Curso: Sistemas Operativos.
