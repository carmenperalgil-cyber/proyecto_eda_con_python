# 📊 Análisis Exploratorio de Datos: Campaña de Marketing Bancario

## 📖 Descripción

Este proyecto realiza un análisis exploratorio de datos sobre campañas de marketing telefónico de una institución bancaria portuguesa. El objetivo es identificar qué factores influyen en que un cliente suscriba un depósito a plazo, a partir de 43.000 registros de contactos realizados entre 2015 y 2019.

El análisis abarca la limpieza y transformación de los datos, un estudio descriptivo de las variables más relevantes, y la visualización de patrones y relaciones clave. Se trabaja con dos datasets: uno con información sobre las llamadas de la campaña y otro con datos demográficos de los clientes, que se combinan mediante un proceso de unión por ID.

---

## 🗂 Estructura del Proyecto

```
eda_project/
├── data/
│   ├── raw/                         # Datos originales sin modificar
│   │   ├── bank-additional.xlsx
│   │   └── customer-details.xlsx
│   └── processed/                   # Datos limpios y combinados
│       ├── bank_clean.csv
│       ├── customer_clean.csv
│       └── merged_clean.csv
├── images/                          # Gráficos generados en el análisis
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
├── notebooks/                       # Notebooks con el análisis completo
│   ├── 01_limpieza_transformacion.ipynb
│   ├── 02_analisis_descriptivo.ipynb
│   └── 03_visualizacion.ipynb
├── src/                             # Scripts con funciones reutilizables
│   ├── data_cleaning.py
│   ├── analysis.py
│   └── visualization.py
├── requirements.txt
└── README.md
```

---

## 🛠 Instalación y Requisitos

Este proyecto usa Python 3.10 y requiere las siguientes librerías:

```bash
pip install -r requirements.txt
```

Librerías necesarias:
- pandas
- numpy
- matplotlib
- seaborn
- openpyxl

Para ejecutar el proyecto, colocar los archivos originales en `data/raw/` y ejecutar los notebooks en orden desde VS Code:

1. `01_limpieza_transformacion.ipynb`
2. `02_analisis_descriptivo.ipynb`
3. `03_visualizacion.ipynb`

---

## 📊 Resultados y Conclusiones

De los 43.000 contactos registrados, 4.844 clientes suscribieron el depósito, lo que representa una tasa de conversión del 11.3%. El dataset está desbalanceado con una proporción aproximada de 8 a 1 entre la clase negativa y la positiva, lo que es habitual en campañas de marketing directo.

### Variables con mayor impacto en la conversión

| Variable | Hallazgo | Correlación |
|---|---|---|
| Duración de la llamada | Media de 9.2 min en suscriptores vs 3.7 min. Presenta data leakage. | +0.405 |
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
La categoría `illiterate` presenta una tasa de conversión aparentemente alta (22%), pero el número de observaciones es muy reducido. Este resultado debe interpretarse con cautela ya que puede estar basado en pocos casos y no refleja un patrón estadísticamente fiable.

### Decisiones de limpieza

Se imputaron los valores nulos en lugar de eliminar filas para conservar el mayor número posible de registros:
- Variables numéricas: mediana, por su robustez frente a outliers.
- Variables categóricas: moda, para mantener la distribución original.

La unión de los dos datasets se realizó mediante LEFT JOIN usando el ID de cliente. El 100% de los registros tiene correspondencia, lo que confirma que ambos datasets describen el mismo conjunto de clientes.

### Conclusiones

- La tasa de conversión es baja (~11%), lo que es habitual en campañas de marketing directo
- La duración de la llamada es el factor más correlacionado con la conversión, aunque presenta data leakage y no es útil para predicción previa al contacto
- El resultado de campañas previas (`poutcome`) es el factor más determinante del análisis
- El número de contactos adicionales dentro de la misma campaña reduce la probabilidad de conversión
- Variables como ocupación y educación aportan segmentación adicional, aunque con matices a considerar
- Estos resultados deben interpretarse como relaciones descriptivas y no como causalidad directa

---

## 🔄 Próximos Pasos

- Aplicar técnicas de balanceo del dataset (oversampling, undersampling) para prepararlo para modelado predictivo
- Construir un modelo de clasificación para predecir la suscripción excluyendo la variable `duration`
- Explorar el impacto de variables macroeconómicas adicionales sobre la conversión
- Ampliar el análisis temporal con más años de datos para detectar tendencias más claras

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Si deseas mejorar el proyecto, por favor abre un pull request o una issue en el repositorio.

---

## ✒️ Autores

- Carmen Peral Gil
- [@carmenperalgil-cyber](https://github.com/carmenperalgil-cyber)

---

Proyecto del módulo Python for Data
