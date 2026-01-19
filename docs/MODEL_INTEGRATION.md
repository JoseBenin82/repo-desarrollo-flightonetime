# ============================================================================
# INTEGRACIÓN DEL MODELO ML - FLIGHTONTIME
# ============================================================================
# Documentación técnica de integración del modelo Random Forest
# Oracle Enterprise Partner | Sistema de Misión Crítica
# ============================================================================

![Versión](https://img.shields.io/badge/Versión-1.0.0-blue)
![Modelo](https://img.shields.io/badge/Modelo-RandomForest-green)

## 📋 Tabla de Contenidos

1. [Visión General](#-visión-general)
2. [Especificaciones del Modelo](#-especificaciones-del-modelo)
3. [Carga del Modelo](#-carga-del-modelo)
4. [Preprocesamiento](#-preprocesamiento)
5. [Predicción](#-predicción)
6. [Manejo de Versiones](#-manejo-de-versiones)
7. [Retraining Pipeline](#-retraining-pipeline)

---

## 🎯 Visión General

FlightOnTime utiliza un modelo **Random Forest Classifier** entrenado con scikit-learn para predecir la puntualidad de vuelos.

**Archivo del Modelo**: `random_forest_v3.joblib`  
**Tamaño**: ~547 MB  
**Tiempo de Carga**: ~40 segundos  
**Tiempo de Inferencia**: ~32ms por predicción

---

## 📊 Especificaciones del Modelo

| Propiedad | Valor |
|-----------|-------|
| **Tipo** | RandomForestClassifier (scikit-learn) |
| **Árboles** | 98 (`n_estimators=98`) |
| **Profundidad Máxima** | 22 (`max_depth=22`) |
| **Random State** | 42 |
| **Features** | 15 características |
| **Tamaño del Archivo** | ~547 MB |
| **Tamaño en Memoria** | ~1.4 GB |

---

## 🔄 Carga del Modelo

### Proceso de Carga

```python
import joblib

# Cargar modelo al iniciar el servicio
model_dict = joblib.load('random_forest_v3.joblib')

model = model_dict['model']
encoders = model_dict['encoders']
feature_names = model_dict['features']
```

### Validación

```python
if model is None:
    raise Exception("Modelo ML no disponible")
```

---

## 🔧 Preprocesamiento

### Features Requeridas (15)

1. `mes_sin`, `mes_cos` - Codificación cíclica del mes
2. `dia_semana_sin`, `dia_semana_cos` - Codificación cíclica del día
3. `es_fin_de_semana` - Indicador binario
4. `MONTH`, `QUARTER`, `DAY_OF_MONTH`, `DAY_OF_WEEK` - Características temporales
5. `OP_UNIQUE_CARRIER`, `ORIGIN`, `DEST` - Codificados con LabelEncoder
6. `CRS_DEP_TIME`, `CRS_ARR_TIME` - Horas programadas
7. `TAIL_NUM` - Número de cola (codificado)

Ver detalles completos en: [CONTRATO_INTEGRACION.md](integration/CONTRATO_INTEGRACION.md)

---

## 🎯 Predicción

### Flujo de Predicción

```python
# 1. Preparar features
features_df = prepare_features(request)

# 2. Aplicar encoders
features_encoded = apply_encoders(features_df, encoders)

# 3. Reordenar según orden esperado
features_ordered = features_encoded[feature_names]

# 4. Predecir
probabilities = model.predict_proba(features_ordered)
prediction = model.predict(features_ordered)

# 5. Extraer resultados
prediccion = int(prediction[0])  # 0 o 1
probabilidad_retraso = float(probabilities[0][1])  # Probabilidad de clase 1
confianza = float(max(probabilities[0]))  # Máxima probabilidad
```

---

## 📦 Manejo de Versiones

### Estructura de Archivos

```
ml-service/
├── random_forest_v3.joblib    # Modelo actual
├── model_v3_info.json         # Información del modelo
└── models/                     # Modelos anteriores (backup)
    ├── random_forest_v2.joblib
    └── random_forest_v1.joblib
```

### Actualización de Modelo

1. Entrenar nuevo modelo
2. Validar performance
3. Guardar como nueva versión
4. Actualizar `model_v3_info.json`
5. Reiniciar servicio ML

---

## 🔄 Retraining Pipeline

### Pipeline Recomendado

1. **Recolección de Datos**: Nuevas predicciones y resultados reales
2. **Preprocesamiento**: Limpieza y feature engineering
3. **Entrenamiento**: Random Forest con nuevos datos
4. **Validación**: Métricas de performance
5. **Despliegue**: Actualizar modelo en producción

---

## 📚 Referencias

- [scikit-learn Random Forest](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html)
- [joblib Documentation](https://joblib.readthedocs.io/)

---

**© 2026 FlightOnTime - Oracle Enterprise Partner**
