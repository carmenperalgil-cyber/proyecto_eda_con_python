# EDA — Campaña de Marketing Bancario

Análisis exploratorio de datos sobre campañas de marketing telefónico de una institución bancaria portuguesa. El objetivo es identificar qué factores influyen en que un cliente suscriba un depósito a plazo.

---

## Estructura del repositorio

```
eda_project/
├── data/
│   ├── raw/
│   │   ├── bank-additional.xlsx
│   │   └── customer-details.xlsx
│   └── processed/
│       ├── bank_clean.csv
│       ├── customer_clean.csv
│       └── merged_clean.csv
├── images/
│   ├── 00_dashboard.png
│   ├── 01_distribucion_objetivo.png
│   ├── 02_duracion_llamada.png
│   ├── 03_conversion_ocupacion.png
│   ├── 04_poutcome.png
│   ├── 05_variables_macro.png
│   ├── 06_contactos_campana.png
│   ├── 07_correlacion.png
│   ├── 08_educacion.png
│   └── 09_evolucion_anual.png
├── notebooks/
│   ├── 01_limpieza_transformacion.ipynb
│   ├── 02_analisis_descriptivo.ipynb
│   └── 03_visualizacion.ipynb
├── src/
│   ├── data_cleaning.py
│   ├── analysis.py
│   └── visualization.py
├── requirements.txt
└── README.md
```

---

## Descripción de los datasets

### bank-additional.xlsx
43.000 registros de contactos telefónicos realizados entre 2015 y 2019.

| Columna | Descripción |
|---|---|
| age | Edad del cliente |
| job | Ocupación |
| marital | Estado civil |
| education | Nivel educativo |
| default | Historial de impago (1/0) |
| housing | Préstamo hipotecario (1/0) |
| loan | Otro préstamo (1/0) |
| contact | Método de contacto |
| duration | Duración en segundos de la última llamada |
| campaign | Número de contactos en esta campaña |
| pdays | Días desde el último contacto previo |
| previous | Contactos anteriores a esta campaña |
| poutcome | Resultado de la campaña anterior |
| emp_var_rate | Tasa de variación del empleo |
| cons_price_idx | Índice de precios al consumidor |
| cons_conf_idx | Índice de confianza del consumidor |
| euribor_3m | Euribor a 3 meses |
| nr_employed | Número de empleados |
| y | Variable objetivo: suscripción (yes/no) |
| date | Fecha del contacto |
| id_ | Identificador único |

### customer-details.xlsx
43.170 clientes distribuidos en 3 hojas (2012, 2013, 2014).

| Columna | Descripción |
|---|---|
| income | Ingreso anual |
| kidhome | Niños en el hogar |
| teenhome | Adolescentes en el hogar |
| dt_customer | Fecha de alta como cliente |
| num_web_visits_month | Visitas web mensuales |
| id | Identificador único |

---

## Cómo ejecutar el proyecto

```bash
git clone https://github.com/TU_USUARIO/eda-marketing-bancario.git
cd eda-marketing-bancario
pip install -r requirements.txt
```

Colocar los archivos originales en `data/raw/` y ejecutar los notebooks en orden desde VS Code:

1. `01_limpieza_transformacion.ipynb`
2. `02_analisis_descriptivo.ipynb`
3. `03_visualizacion.ipynb`

---

## Pasos del análisis

### Notebook 1 — Limpieza, Transformación y Unión de Datasets

Los datos originales presentaban varios problemas que fue necesario corregir antes de realizar cualquier análisis.

Se eliminaron columnas innecesarias como `Unnamed: 0`, que era un índice duplicado sin valor analítico.

Se corrigieron los formatos numéricos incorrectos en `euribor_3m` y `cons_price_idx`, que mezclaban enteros grandes (4857, equivalente a 4.857) con strings con coma decimal ('4,86'). Las fechas estaban escritas en español ('2-agosto-2019') y se convirtieron a formato datetime estándar.

Se imputaron los valores nulos en lugar de eliminar filas, para conservar el mayor número posible de registros:
- Variables numéricas (`age`, `euribor_3m`, `cons_price_idx`): imputación con la mediana, por su robustez frente a outliers.
- Variables categóricas (`job`, `education`, `marital`, `default`): imputación con la moda, para mantener la distribución original.

La unión de los dos datasets se realizó mediante LEFT JOIN usando el ID de cliente, para conservar todos los registros del dataset principal aunque no tuvieran correspondencia en customers. En este caso el 100% de los registros tiene match.

| Problema | Solución |
|---|---|
| Columna `Unnamed: 0` — índice duplicado | Eliminada |
| `euribor_3m` y `cons_price_idx` — formato mixto | Normalización con try/except |
| `cons_conf_idx` — coma decimal | Conversión a float |
| Fechas en español | Parseo y extracción de mes y año |
| Valores en mayúsculas (`poutcome`) | Normalización con isinstance para preservar nulos |
| Nulos en variables numéricas | Mediana |
| Nulos en variables categóricas | Moda |

### Notebook 2 — Análisis Descriptivo

La tasa de conversión global es del 11.3%, lo que indica un dataset muy desbalanceado (proporción 8:1), habitual en campañas de marketing real.

**Análisis de la variable duración**

La duración de la llamada es una de las variables más relevantes para explicar la conversión. Los clientes que suscribieron hablaron una media de 9.2 minutos frente a 3.7 minutos de los que no lo hicieron, con una correlación de +0.405.

Sin embargo, esta variable presenta data leakage: solo se conoce después de la llamada, por lo que es útil para explicar el resultado pero no para predecirlo antes del contacto. En un contexto de modelado predictivo sería necesario excluirla del entrenamiento.

**Análisis de `poutcome` y `previous`**

El resultado de campañas previas (`poutcome`) es el factor más determinante del análisis, con tasas de conversión significativamente superiores en clientes previamente exitosos (65.3% frente al 8.8% de los nunca contactados).

El número de contactos previos (`previous`) muestra una relación positiva con la conversión (+0.233). Sin embargo, este efecto está condicionado por el resultado de campañas anteriores (`poutcome`), ya que `previous` no distingue entre contactos exitosos y fallidos.

**Análisis de educación**

La categoría `illiterate` presenta una tasa de conversión elevada, aunque este resultado debe interpretarse con cautela debido al bajo número de observaciones. Con pocos registros, la tasa puede estar distorsionada por casos puntuales.

### Notebook 3 — Visualización

- Distribución de la variable objetivo
- Duración de llamada por resultado
- Tasa de conversión por ocupación y educación
- Impacto del resultado de campaña anterior
- Variables macroeconómicas por resultado
- Número de contactos frente a tasa de conversión
- Matriz de correlación
- Evolución anual
- Dashboard resumen
- Conclusiones del análisis

---

## Principales hallazgos

De los 43.000 contactos registrados, 4.844 clientes suscribieron el depósito, lo que representa una tasa de conversión del 11.3%. El dataset está desbalanceado con una proporción aproximada de 8 a 1 entre la clase negativa y la positiva.

### Variables con mayor impacto en la conversión

| Variable | Hallazgo | Correlación |
|---|---|---|
| Duración de la llamada | Media de 9.2 min en suscriptores vs 3.7 min. Mayor correlación con conversión. Presenta data leakage. | +0.405 |
| Contactos previos (`previous`) | Mayor historial de contacto se asocia a mayor conversión. Efecto condicionado por `poutcome`. | +0.233 |
| `emp_var_rate` | Variación negativa del empleo coincide con más suscripciones | -0.298 |
| `euribor_3m` | Tipos de interés bajos favorecen la suscripción | -0.266 |
| `poutcome = success` | 65.3% de conversión. Factor más determinante del análisis. | — |
| Ocupación | Estudiantes (31.3%) y jubilados (25.2%) muy por encima de la media | — |
| Número de contactos | A partir del segundo contacto la tasa cae de forma consistente | — |

### Notas sobre la interpretación

**Duración de la llamada y data leakage**
La variable `duration` presenta la correlación más alta con la conversión (+0.405), pero solo se conoce tras la interacción con el cliente. Por tanto, es útil para explicar el comportamiento pero no para predecirlo antes del contacto. En un contexto de modelado predictivo sería necesario excluirla del entrenamiento.

**`poutcome` como factor determinante**
El resultado de campañas previas (`poutcome`) es el factor más determinante del análisis, con tasas de conversión significativamente superiores en clientes previamente exitosos. Priorizar estos clientes multiplica la eficiencia de la campaña.

**La variable `previous` y su relación con `poutcome`**
El número de contactos previos (`previous`) tiene una correlación positiva con la conversión (+0.233). Sin embargo, este efecto está fuertemente condicionado por el resultado de campañas anteriores (`poutcome`), ya que `previous` no distingue entre contactos exitosos y fallidos.

**Categoría `illiterate` en educación**
La categoría `illiterate` presenta una tasa de conversión aparentemente alta (22%), pero el número de observaciones es muy reducido. Este resultado debe interpretarse con cautela ya que puede estar basado en un número reducido de casos y no refleja un patrón estadísticamente fiable.

### Perfil del cliente con mayor probabilidad de suscripción

El siguiente perfil combina los factores de mayor impacto. No es una regla fija sino una combinación de factores que, de darse juntos, aumentan la probabilidad de conversión:

- Resultado exitoso en campaña anterior
- Ocupación de estudiante o jubilado
- Llamada de larga duración
- Contexto de euribor bajo
- Pocos contactos dentro de la misma campaña

### Conclusiones

- La tasa de conversión es baja (~11%), lo que es habitual en campañas de marketing directo
- La duración de la llamada es el factor más correlacionado con la conversión, aunque presenta data leakage y no es útil para predicción previa al contacto
- El resultado de campañas previas (`poutcome`) es el factor más determinante del análisis
- El número de contactos adicionales dentro de la misma campaña reduce la probabilidad de conversión
- Variables como ocupación y educación aportan segmentación adicional, aunque con matices a considerar
- Estos resultados deben interpretarse como relaciones descriptivas y no como causalidad directa

---

## Tecnologías utilizadas

Python, Pandas y Visual Studio Code, con apoyo de las librerías NumPy, Matplotlib y Seaborn para operaciones numéricas y visualización.

---

Proyecto del módulo Python for Data
