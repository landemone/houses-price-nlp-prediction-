# Reto III: NLP Avanzado - Prediccion de Rango Salarial

## 1. Contexto

Reto del tercer modulo de **Procesamiento del Lenguaje Natural Avanzado** del Colegio de Matematicas Bourbaki. Trabajo individual con 2 horas de tiempo, supervisado por Leon Palafox.

> La evaluacion del curso completo se hara al terminar todos los modulos, por lo tanto el trabajo de este reto no contara para esa calificacion; es solo para fomentar el aprendizaje.

---

## 2. Requerimientos Funcionales

### 2.1 Dataset

| Campo | Detalle |
|-------|---------|
| **Nombre** | Job Dataset |
| **Archivo** | `data/raw/job_descriptions.csv` |
| **Tipo** | Datos sinteticos de postings de empleo |
| **Idioma** | Ingles |

#### Columnas del Dataset

| Columna | Descripcion | Tipo |
|---------|-------------|------|
| `Job Id` | Identificador unico del posting | ID |
| `Experience` | Anios de experiencia requeridos | Texto/Numerico |
| `Qualifications` | Nivel educativo requerido | Categorico |
| `Salary Range` | **Variable objetivo (Y)** - Rango salarial ofrecido | **Categorico** |
| `Location` | Ciudad del empleo | Categorico |
| `Country` | Pais del empleo | Categorico |
| `Latitude` | Latitud de la ubicacion | Numerico |
| `Longitude` | Longitud de la ubicacion | Numerico |
| `Work Type` | Tipo de empleo (full-time, part-time, contract) | Categorico |
| `Company Size` | Tamanio de la empresa | Categorico |
| `Job Posting Date` | Fecha de publicacion | Fecha |
| `Preference` | Preferencia de genero del candidato | Categorico |
| `Contact Person` | Nombre del reclutador | Texto |
| `Contact` | Informacion de contacto | Texto |
| `Job Title` | Titulo del puesto | Texto |
| `Role` | Categoria del rol | Categorico |
| `Job Portal` | Plataforma de publicacion | Categorico |
| `Job Description` | **Columna clave** - Descripcion detallada del puesto | Texto largo |
| `Benefits` | Beneficios ofrecidos | Texto |
| `Skills` | Habilidades requeridas | Texto |
| `Responsibilities` | Responsabilidades del puesto | Texto |
| `Company Name` | Nombre de la empresa | Texto |
| `Company Profile` | Perfil de la empresa | Texto largo |

### 2.2 Objetivo de Prediccion

- **Variable objetivo**: `Salary Range` (categorica)
- **Tipo de problema**: **Clasificacion** (no regresion)
- **Requisito obligatorio**: Incorporar la columna `Job Description` en la implementacion

### 2.3 Estrategias Requeridas

Se deben implementar **ambas** estrategias del modulo:

#### Estrategia 1: Hibrida (Embeddings + Features Numericos)

1. Generar embeddings de columnas de texto (principalmente `Job Description`)
2. Extraer/codificar features numericos y categoricos del dataset
3. Concatenar embeddings con features numericos
4. Entrenar clasificador sobre la matriz combinada

#### Estrategia 2: Texto Unificado (Embedding Unico)

1. Convertir datos tabulares a texto narrativo usando LLM (prosa)
2. Combinar prosa generada con `Job Description` original
3. Generar un unico embedding del texto unificado
4. Entrenar clasificador solo sobre embeddings

### 2.4 Precauciones Especificas

| Precaucion | Detalle |
|------------|---------|
| **Idioma** | El dataset esta en ingles. Los prompts del LLM deben ser en ingles (no espaniol ni mezclado) |
| **Consumo API** | Minimizar llamadas a la API de OpenAI. Usar cache agresivamente |

### 2.5 Libertad de Implementacion

- Libre eleccion de modelo de clasificacion
- Libre eleccion de tecnicas de preprocesamiento
- Se deben implementar las dos estrategias obligatoriamente

---

## 3. Requerimientos Tecnicos (derivados de la arquitectura existente)

### 3.1 Cambios Clave vs. Proyecto Actual (houses)

| Aspecto | Proyecto Actual (Houses) | Reto III (Jobs) |
|---------|--------------------------|-----------------|
| Problema | Regresion (predecir precio) | **Clasificacion** (predecir rango salarial) |
| Idioma datos | Espaniol | **Ingles** |
| Variable Y | `price` (continua, float) | `Salary Range` (categorica) |
| Modelo | Ridge Regression | **Clasificador** (LogisticRegression, XGBoost, etc.) |
| Metricas | MAPE, RMSE, R2 | **Accuracy, F1-Score, Precision, Recall, Confusion Matrix, ROC-AUC** |
| Texto principal | `desc` (descripcion de propiedad) | `Job Description` |
| Features numericos | recamara, banio, estacionamiento, metros_* | Latitude, Longitude, Experience (parseado) |
| Features categoricos | ciudad, zona, tipo_propiedad | Work Type, Qualifications, Role, Country, Company Size |
| Prompt LLM | Espaniol (bienes raices) | **Ingles** (mercado laboral) |

### 3.2 Modulos a Modificar/Crear

| Modulo | Accion | Descripcion |
|--------|--------|-------------|
| `src/config.py` | **Modificar** | Nuevos defaults: columnas del Job Dataset, features, modelo de clasificacion |
| `src/preprocess.py` | **Modificar** | Parsear `Salary Range` como categorias, limpiar texto en ingles, codificar categoricos, extraer numericos |
| `src/generate_prose.py` | **Modificar** | Nuevo prompt en ingles para datos de empleo, nuevas columnas tabulares |
| `src/generate_embeddings.py` | Sin cambios | Funciona igual (texto -> embeddings via OpenAI) |
| `src/train.py` | **Modificar** | Reemplazar Ridge por clasificador(es). Agregar `LabelEncoder` para `Salary Range` |
| `src/evaluate.py` | **Modificar** | Metricas de clasificacion: accuracy, f1, precision, recall, confusion matrix |
| `src/run_pipeline.py` | **Modificar** | Adaptar pipeline completo: Y categorico, nuevas metricas, reporte actualizado |
| `src/cache.py` | Sin cambios | Sistema de cache reutilizable tal cual |
| `src/openai_client.py` | Sin cambios | Cliente OpenAI reutilizable |
| `notebooks/` | **Crear nuevo** | Notebook para el Reto III con visualizaciones de clasificacion |

---

## 4. Plan de Implementacion

### Fase 1: Configuracion y Preprocesamiento

#### 1.1 Actualizar `src/config.py`

- Cambiar `PreprocessConfig`:
  - `numeric_cols`: `["Latitude", "Longitude"]` (y `Experience` tras parsing)
  - `feature_cols`: columnas relevantes del Job Dataset
  - `text_col`: `"Job Description"` (columna principal de texto)
  - `target_col`: `"Salary Range"`
  - `categorical_cols`: `["Work Type", "Qualifications", "Role", "Country", "Company Size"]`
- Cambiar `ModelConfig`:
  - Agregar tipo de clasificador y sus hiperparametros
  - Mantener `test_size`, `random_state`
- Cambiar `ProseConfig`:
  - `system_prompt` en ingles para contexto de mercado laboral
- Cambiar `PipelineConfig`:
  - `input_file`: `"data/raw/job_descriptions.csv"`

#### 1.2 Actualizar `src/preprocess.py`

- `load_dataset()`: sin cambios (generico)
- `clean_text()`: adaptar regex para ingles (quitar filtro de acentos espaniol)
- Nuevo `parse_salary_range()`: encodear `Salary Range` como categorias numericas (LabelEncoder)
- Nuevo `encode_categorical_features()`: One-Hot o Ordinal encoding para categoricos
- `prepare_features()`: adaptar para columnas del Job Dataset
- `get_numeric_features()`: incluir categoricos codificados + numericos

#### 1.3 Verificar Dataset

- Cargar `data/raw/job_descriptions.csv`
- Analizar valores unicos de `Salary Range` (cuantas categorias hay)
- Identificar missing values
- Determinar distribucion de clases (balance/desbalance)

### Fase 2: Estrategia 1 - Hibrida

#### 2.1 Embeddings de Texto

- Generar embeddings de `Job Description` via OpenAI `text-embedding-3-small`
- Reutilizar `src/generate_embeddings.py` sin cambios
- Cache habilitado para no repetir llamadas API

#### 2.2 Features Numericos/Categoricos

- Escalar features numericos: `Latitude`, `Longitude`, `Experience`
- Codificar features categoricos: `Work Type`, `Qualifications`, `Role`, etc.
- Concatenar: `[embeddings_1536 | numeric_scaled | categorical_encoded]`

#### 2.3 Entrenamiento Hibrido

- `X_hybrid = np.hstack([embeddings, numeric_features, categorical_features])`
- Entrenar clasificador (opciones recomendadas):
  - `LogisticRegression` (baseline lineal, analogo a Ridge del proyecto actual)
  - `XGBClassifier` (mejor rendimiento general)
  - `RandomForestClassifier` (bueno para features mixtos)
- Evaluar con metricas de clasificacion

### Fase 3: Estrategia 2 - Texto Unificado

#### 3.1 Generacion de Prosa (LLM)

- Adaptar `src/generate_prose.py`:
  - Nuevo `_build_prompt()` en ingles con columnas del Job Dataset:
    ```
    Convert these job posting attributes into 2-3 concise sentences:
    Job Title: {Job Title}
    Role: {Role}
    Experience: {Experience}
    Qualifications: {Qualifications}
    Work Type: {Work Type}
    Location: {Location}, {Country}
    Company Size: {Company Size}
    Skills: {Skills}
    Benefits: {Benefits}
    ```
  - Nuevo `system_prompt`: `"You are a job market analyst. Generate concise job summaries."`
- Cache de prosa para minimizar consumo API

#### 3.2 Texto Unificado + Embedding

- Combinar prosa generada + `Job Description` original
- Generar embedding unico del texto combinado
- `X_unified = embeddings_unified` (1,536 dimensiones)

#### 3.3 Entrenamiento Unificado

- Entrenar mismo tipo de clasificador sobre solo embeddings
- Evaluar con mismas metricas

### Fase 4: Evaluacion y Reporte

#### 4.1 Actualizar `src/evaluate.py`

- Reemplazar metricas de regresion por clasificacion:
  ```python
  {
      "accuracy": accuracy_score(y_true, y_pred),
      "f1_weighted": f1_score(y_true, y_pred, average="weighted"),
      "f1_macro": f1_score(y_true, y_pred, average="macro"),
      "precision": precision_score(y_true, y_pred, average="weighted"),
      "recall": recall_score(y_true, y_pred, average="weighted"),
  }
  ```
- Generar confusion matrix
- Calcular ROC-AUC si es multiclase (one-vs-rest)

#### 4.2 Actualizar Reporte (`run_pipeline.py`)

- Adaptar `_build_report()`:
  - Titulo: "Job Salary Range NLP Prediction Report"
  - Metricas de clasificacion en vez de regresion
  - Tabla comparativa Hibrido vs Unificado
  - Numero de categorias de `Salary Range`
  - Distribucion de clases

#### 4.3 Comparacion de Estrategias

- Tabla resumen:
  | Metrica | Hibrida | Unificada |
  |---------|---------|-----------|
  | Accuracy | X% | X% |
  | F1 (weighted) | X | X |
  | F1 (macro) | X | X |
  | Dimensiones | 1536 + N | 1536 |

### Fase 5: Notebook Exploratorio

#### 5.1 Crear `notebooks/02_job_salary_prediction.ipynb`

- Celda 1: Carga y exploracion del dataset
- Celda 2: Analisis de `Salary Range` (distribucion, categorias)
- Celda 3: EDA de `Job Description` (longitud, wordcloud, etc.)
- Celda 4: Preprocesamiento
- Celda 5: Estrategia 1 - Hibrida
- Celda 6: Estrategia 2 - Unificada
- Celda 7: Comparacion y visualizaciones
  - Confusion matrices side-by-side
  - Barplot de metricas comparativas
  - ROC curves

---

## 5. Consideraciones de Diseno

### 5.1 Manejo del Idioma

- El dataset esta en **ingles** -> prompts del LLM en **ingles**
- No mezclar idiomas en prompts (ni espaniol ni spanglish)
- El sistema de cache diferenciara automaticamente por prompt distinto

### 5.2 Consumo de API

| Operacion | Llamadas estimadas | Estrategia de ahorro |
|-----------|-------------------|----------------------|
| Embeddings de `Job Description` | N/batch_size (100) | Cache persistente |
| Generacion de prosa | N filas (1 llamada por fila) | Cache persistente |
| Embeddings unificados | N/batch_size (100) | Cache persistente |

- Usar `--no-llm` para pruebas sin LLM
- Usar `--strategy hybrid` para probar solo sin prosa
- Cache habilitado por defecto

### 5.3 Clasificacion Multiclase

- `Salary Range` puede tener multiples categorias (ej: "$30K-$50K", "$50K-$70K", etc.)
- Usar `LabelEncoder` para convertir a enteros
- Modelos multiclase nativos: LogisticRegression(multi_class="multinomial"), XGBClassifier
- Metricas con `average="weighted"` para manejar desbalance

### 5.4 Arquitectura Reutilizada

Los siguientes modulos se reutilizan **sin modificacion**:

- `src/cache.py` - CacheManager (hash-based, pickle persistence)
- `src/openai_client.py` - Factory de cliente OpenAI
- `src/generate_embeddings.py` - Generacion de embeddings por lotes

El patron arquitectonico se mantiene identico:
```
Config (dataclasses) -> Preprocess -> Embeddings -> [Prose] -> Train -> Evaluate -> Report
```

---

## 6. Criterios de Aceptacion

- [ ] El pipeline carga y procesa `data/raw/job_descriptions.csv`
- [ ] La columna `Job Description` se incorpora en ambas estrategias
- [ ] **Estrategia 1 (Hibrida)**: embeddings de texto + features numericos/categoricos concatenados
- [ ] **Estrategia 2 (Unificada)**: prosa LLM + Job Description -> embedding unico
- [ ] La variable objetivo `Salary Range` se predice como clasificacion categorica
- [ ] Las metricas son de clasificacion (accuracy, F1, precision, recall)
- [ ] Los prompts del LLM estan en ingles
- [ ] El cache minimiza consumo de API
- [ ] Se genera reporte comparativo de ambas estrategias
- [ ] El pipeline es ejecutable via CLI: `python -m src.run_pipeline --input-file data/raw/job_descriptions.csv`

---

## 7. Comandos de Ejecucion

```bash
# Activar entorno virtual
source .venv/bin/activate

# Ejecutar ambas estrategias
python -m src.run_pipeline --input-file data/raw/job_descriptions.csv --strategy both

# Solo estrategia hibrida (sin LLM)
python -m src.run_pipeline --input-file data/raw/job_descriptions.csv --strategy hybrid --no-llm

# Sin cache (forzar recalculo)
python -m src.run_pipeline --input-file data/raw/job_descriptions.csv --no-cache
```