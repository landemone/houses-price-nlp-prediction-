# NLP Strategies for Prediction: Houses & Job Salary

Proyecto que explora **estrategias avanzadas de NLP** comparando dos enfoques para aprovechar texto no estructurado junto con datos tabulares. Incluye dos casos de uso independientes sobre la misma arquitectura modular.

---

## Reto III: Job Salary Range Classification

**Objetivo**: Predecir el rango salarial (`Salary Range`) de postings de empleo usando la columna `Job Description` como fuente principal de texto.

### Dataset

**Job Dataset** -- coleccion sintetica de postings de empleo (1.6M filas, muestreadas a 3,000).

| Columna clave | Descripcion |
|---------------|-------------|
| `Salary Range` | Variable objetivo (categorica, binneada en 5 clases) |
| `Job Description` | Descripcion del puesto (texto principal para embeddings) |
| `Experience` | Anios de experiencia requeridos |
| `Qualifications` | Nivel educativo |
| `Work Type` | Full-time, Part-time, Contract, Intern, Temporary |
| `Role` | Categoria del rol |
| `Company Size` | Tamanio de la empresa |
| `latitude` / `longitude` | Coordenadas de ubicacion |

### Analisis exploratorio

Los 561 rangos salariales unicos se agruparon en 5 categorias basadas en el punto medio del rango:

| Bin | Rango salarial (midpoint) |
|-----|:-------------------------:|
| Bin_0 | $67K - $73K |
| Bin_1 | $73K - $79K |
| Bin_2 | $79K - $85K |
| Bin_3 | $85K - $91K |
| Bin_4 | $91K - $97K |

**Distribucion de clases**:

![Distribucion de clases salariales](reports/figures/salary_class_distribution.png)

| Clase | Rango salarial (midpoint) | Muestras | Porcentaje |
|-------|:-------------------------:|:--------:|:----------:|
| 1 | $67K - $73K | 479 | 16.0% |
| 2 | $73K - $79K | 690 | 23.0% |
| 3 | $79K - $85K | 725 | 24.2% |
| 4 | $85K - $91K | 695 | 23.2% |
| 5 | $91K - $97K | 411 | 13.7% |

**Longitud de Job Description** -- promedio de ~200 caracteres / ~30 palabras por descripcion:

![Longitud de Job Description](reports/figures/job_description_lengths.png)

**Feature engineering**:
- Numeric features: 5 columnas (latitude, longitude, Company Size, experience_min, experience_max)
- Categorical features: 389 columnas (One-Hot de Work Type, Qualifications, Role)

### Estrategias implementadas

#### Estrategia 1: Hibrida (Embeddings + Tabular)
1. Embeddings de `Job Description` via OpenAI `text-embedding-3-small` (1,536 dims)
2. Features numericos escalados: latitude, longitude, Company Size, experience_min, experience_max
3. Features categoricos (One-Hot): Work Type, Qualifications, Role (389 dims)
4. Concatenacion → **matriz de 1,930 dimensiones**
5. Clasificacion con LogisticRegression

#### Estrategia 2: Texto Unificado
1. Conversion de datos tabulares a prosa narrativa via GPT-4o-mini
2. Combinacion de prosa generada + Job Description original
3. Embedding unico del texto unificado (**1,536 dims**)
4. Clasificacion con LogisticRegression

**Ejemplo de prosa generada** (Estrategia 2):
> *"The Procurement Manager will serve as the Supplier Diversity Manager, focusing on enhancing supplier diversity programs and implementing diversity and inclusion initiatives. Candidates should have 5 to 10 years of experience, a BBA, and strong skills in vendor outreach, strategic planning, and relationship building. This contract position is based in Panama City, Panama, and offers benefits such as transportation assistance, professional development opportunities, and profit-sharing."*

### Resultados

#### Tabla comparativa

| Metrica | Hybrid (Emb + Tabular) | Unified Text | Ganador |
|---------|:----------------------:|:------------:|:-------:|
| **Accuracy** | 22.17% | **24.67%** | Unified |
| **F1 (weighted)** | **0.2137** | 0.2137 | Empate |
| **F1 (macro)** | **0.1990** | 0.1866 | Hybrid |
| **Precision** | **0.2122** | 0.2088 | Hybrid |
| **Recall** | 0.2217 | **0.2467** | Unified |
| **Dimensiones** | 1,930 | 1,536 | -- |

#### Comparacion visual de metricas

![Comparacion de estrategias](reports/figures/strategy_comparison_bar.png)

#### Classification Report -- Hybrid

```
                precision    recall  f1-score   support

   $67K-$73K       0.19      0.14      0.16        96
   $73K-$79K       0.22      0.28      0.25       138
   $79K-$85K       0.25      0.28      0.26       145
   $85K-$91K       0.24      0.26      0.25       139
   $91K-$97K       0.12      0.06      0.08        82

    accuracy                           0.22       600
   macro avg       0.20      0.20      0.20       600
weighted avg       0.21      0.22      0.21       600
```

#### Classification Report -- Unified

```
                precision    recall  f1-score   support

   $67K-$73K       0.14      0.03      0.05        96
   $73K-$79K       0.21      0.24      0.22       138
   $79K-$85K       0.29      0.45      0.35       145
   $85K-$91K       0.25      0.33      0.29       139
   $91K-$97K       0.08      0.01      0.02        82

    accuracy                           0.25       600
   macro avg       0.19      0.21      0.19       600
weighted avg       0.21      0.25      0.21       600
```

#### Confusion Matrices

![Confusion Matrices lado a lado](reports/figures/confusion_matrices_side_by_side.png)

| | Confusion Matrix Hybrid | Confusion Matrix Unified |
|---|---|---|
| | ![Hybrid](reports/figures/confusion_matrix_hybrid.png) | ![Unified](reports/figures/confusion_matrix_unified.png) |

### Analisis de resultados

- **Ganador general**: Unified Text con +2.50 pp en accuracy sobre Hybrid
- Ambas estrategias superan levemente el **baseline aleatorio** (20% para 5 clases)
- La estrategia **Unified destaca en Bin_2 y Bin_3** (clases centrales) con recall de 0.45 y 0.33
- La estrategia **Hybrid distribuye mejor** las predicciones entre todas las clases (F1 macro superior)
- Los bins extremos ($67K-$73K y $91K-$97K) son dificiles para ambas estrategias
- **El rendimiento bajo es esperado**: el dataset es sintetico (generado con Faker) y los salarios no tienen correlacion real con las descripciones de puesto

---

## Caso original: House Price Prediction (Regression)

**Objetivo**: Predecir precios de propiedades inmobiliarias en Mexico usando descripciones textuales y datos estructurados.

### Dataset

**Source**: Listados de EasyBroker (963 muestras, ciudades de Monterrey y Merida).

| Campo | Descripcion |
|-------|-------------|
| `price` | Precio de venta en MXN (variable objetivo) |
| `desc` | Descripcion de la propiedad |
| `recamara` | Recamaras |
| `banio` | Banos |
| `estacionamiento` | Estacionamientos |
| `metros_construccion` | Area de construccion (m2) |
| `metros_terreno` | Area de terreno (m2) |

### Resultados

| Estrategia | MAPE |
|------------|------|
| Hybrid (Embeddings + Tabular) | 23.36% |
| Unified Text | **8.99%** |

**La estrategia Unified Text supero por 14.37 puntos porcentuales**, demostrando que convertir toda la informacion en texto narrativo coherente antes de generar embeddings produce predicciones superiores.

---

## Estructura del proyecto

```
houses-price-nlp-prediction/
├── README.md
├── REQUIREMENTS.md                        # Requerimientos del Reto III
├── pyproject.toml                         # Configuracion del proyecto
├── .env.example                           # Template de variables de entorno
├── .gitignore
├── LICENSE
│
├── data/raw/
│   ├── houses_dataset.csv                 # Dataset de propiedades (963 filas)
│   └── job_descriptions.csv               # Job Dataset (1.6M filas)
│
├── notebooks/
│   ├── 01_nlp_price_prediction.ipynb      # Analisis de precios de casas
│   └── 02_job_salary_prediction.ipynb     # Analisis de rango salarial (Reto III)
│
├── src/
│   ├── __init__.py
│   ├── config.py                          # Configuracion con dataclasses
│   ├── openai_client.py                   # Factory del cliente OpenAI
│   ├── cache.py                           # Cache persistente (pickle)
│   ├── preprocess.py                      # Preprocesamiento y feature engineering
│   ├── generate_embeddings.py             # Embeddings via OpenAI API
│   ├── generate_prose.py                  # Generacion de prosa via LLM
│   ├── train.py                           # Entrenamiento (clasificacion/regresion)
│   ├── evaluate.py                        # Metricas de evaluacion
│   └── run_pipeline.py                    # Orquestacion del pipeline completo
│
├── reports/figures/                       # Graficas generadas
│   ├── salary_class_distribution.png
│   ├── job_description_lengths.png
│   ├── confusion_matrix_hybrid.png
│   ├── confusion_matrix_unified.png
│   ├── strategy_comparison_bar.png
│   └── confusion_matrices_side_by_side.png
│
└── outputs/
    ├── report.md                          # Reporte de resultados
    ├── results.csv                        # Metricas en CSV
    ├── cache/                             # Embeddings y prosa cacheados
    └── model/                             # Modelos entrenados y artefactos
```

## Instalacion

```bash
git clone https://github.com/YOUR_USERNAME/houses-price-nlp-prediction.git
cd houses-price-nlp-prediction
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Configurar API key de OpenAI:
```bash
cp .env.example .env
# Editar .env con tu OPENAI_API_KEY
```

## Uso

### Pipeline CLI (Reto III - Job Salary)

```bash
# Ambas estrategias
python -m src.run_pipeline --strategy both

# Solo hibrida (sin llamadas LLM)
python -m src.run_pipeline --strategy hybrid --no-llm

# Solo unificada
python -m src.run_pipeline --strategy unified

# Sin cache (forzar recalculo)
python -m src.run_pipeline --no-cache

# Con archivo de configuracion custom
python -m src.run_pipeline --config config.json
```

### Notebooks

```bash
jupyter notebook notebooks/02_job_salary_prediction.ipynb   # Reto III
jupyter notebook notebooks/01_nlp_price_prediction.ipynb     # Houses
```

## Tecnologias

- **Python 3.10+**
- **OpenAI API** -- text-embedding-3-small (embeddings) + GPT-4o-mini (generacion de prosa)
- **scikit-learn** -- LogisticRegression, Ridge, StandardScaler, OneHotEncoder, LabelEncoder
- **pandas / numpy** -- Manipulacion de datos
- **matplotlib / seaborn** -- Visualizacion
- **python-dotenv** -- Manejo de variables de entorno
- **tqdm** -- Barras de progreso

## Arquitectura

```
Config (dataclasses) → Preprocess → Embeddings → [Prose LLM] → Train → Evaluate → Report
                                        ↑                          ↑
                                   CacheManager ──────────── CacheManager
```

Patrones clave:
- **Configuration-driven**: Dataclasses con defaults y override via JSON/CLI
- **Strategy pattern**: Hybrid vs Unified como estrategias intercambiables
- **Cache layer**: Persistencia con pickle para evitar llamadas API repetidas
- **Lazy initialization**: Cliente OpenAI se crea solo cuando hay cache miss

## Licencia

MIT License -- ver [LICENSE](LICENSE).

## Autor

**Sergio Landin**

## Agradecimientos

- Reto del curso NLP Avanzado del [Colegio de Matematicas Bourbaki](https://colegio-bourbaki.com)
- Dataset de casas: EasyBroker
- Job Dataset: Kaggle (sintetico, generado con Python Faker)
