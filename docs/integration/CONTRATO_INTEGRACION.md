# ============================================================================
# CONTRATO DE INTEGRACIÓN - FLIGHTONTIME API
# ============================================================================
# Documento técnico que define el contrato JSON entre servicios
# Basado en auditoría técnica detallada y revisión del código fuente
# ============================================================================

## 1. INFORMACIÓN GENERAL

**Versión del Contrato**: 2.0.0  
**Fecha**: 2026-01-08  
**Propietario**: Equipo3 FlightOnTime  
**Protocolo**: HTTP/HTTPS  
**Formato**: JSON  
**Encoding**: UTF-8  
**Modelo ML**: RandomForestClassifier v3 (random_forest_v3.joblib)  
**Árboles del Modelo**: 98  
**Características del Modelo**: 15 features  

---

## 2. ENDPOINTS

### 2.1 Backend API (Puerto 8080)

**Base URL**: `http://localhost:8080/api`

#### 2.1.1 POST /predict

**Descripción**: Realiza una predicción de puntualidad de vuelo

**Headers Requeridos**:
```
Content-Type: application/json
```

**Query Parameters**:
| Parámetro | Tipo    | Requerido | Default | Descripción                    |
|-----------|---------|-----------|---------|--------------------------------|
| mock      | boolean | No        | false   | Si true, usa respuesta mock    |

**Request Body**:
```json
{
  "aerolinea": "string",      // REQUERIDO: Código IATA de aerolínea (2 letras)
  "origen": "string",         // REQUERIDO: Código IATA (3 letras mayúsculas)
  "destino": "string",        // REQUERIDO: Código IATA (3 letras mayúsculas)
  "fecha_partida": "string"   // OPCIONAL: ISO-8601 (ej: "2025-12-25T14:30:00")
}
```

**Especificación Detallada de Parámetros de Entrada**:

| Parámetro | Tipo | Requerido | Formato | Validación | Ejemplo | Descripción |
|-----------|------|-----------|---------|------------|---------|-------------|
| `aerolinea` | String | ✅ Sí | 2 letras mayúsculas | Debe existir en lista válida | `"DL"`, `"WN"`, `"AA"` | Código IATA de aerolínea (NO numérico). Se normaliza a mayúsculas |
| `origen` | String | ✅ Sí | 3 letras mayúsculas | Regex: `^[A-Z]{3}$`, debe existir en diccionario | `"ATL"`, `"JFK"`, `"LAX"` | Código IATA del aeropuerto de origen |
| `destino` | String | ✅ Sí | 3 letras mayúsculas | Regex: `^[A-Z]{3}$`, debe existir en diccionario | `"SFO"`, `"MIA"`, `"ORD"` | Código IATA del aeropuerto de destino |
| `fecha_partida` | String | ❌ No | ISO-8601 | `YYYY-MM-DDTHH:mm:ss` o `YYYY-MM-DDTHH:mm:ssZ` | `"2026-01-15T14:30:00"` | Fecha/hora de partida. Si no se proporciona, usa fecha/hora actual |

**Validaciones Aplicadas**:
1. `aerolinea`: 
   - No puede estar vacío (`@NotBlank`)
   - Debe ser un código IATA válido de 2 letras
   - Debe existir en la lista de aerolíneas soportadas (ver sección 3.2)
   - Se normaliza a mayúsculas automáticamente
   - Debe tener aeropuertos disponibles para esa aerolínea

2. `origen`:
   - No puede estar vacío (`@NotBlank`)
   - Debe cumplir regex: `^[A-Z]{3}$`
   - Debe existir en el diccionario de aeropuertos (397 aeropuertos soportados)
   - Debe estar disponible para la aerolínea especificada
   - Debe ser diferente de `destino`

3. `destino`:
   - No puede estar vacío (`@NotBlank`)
   - Debe cumplir regex: `^[A-Z]{3}$`
   - Debe existir en el diccionario de aeropuertos
   - Debe estar disponible para la aerolínea especificada
   - Debe ser diferente de `origen`

4. `fecha_partida`:
   - Si se proporciona, debe ser formato ISO-8601 válido
   - Si no se proporciona o es inválida, se usa la fecha/hora actual del servidor
   - Se acepta con o sin zona horaria (Z o offset)

**Códigos de Error de Validación**:
- `400 Bad Request`: Si alguna validación falla
- Mensajes de error descriptivos por campo inválido

**Response Body (200 OK)**:
```json
{
  "prediccion": integer,               // 0 = Puntual, 1 = Retrasado
  "probabilidad_retraso": number,      // 0.0 - 1.0
  "confianza": number,                 // 0.0 - 1.0
  "distancia_km": number,              // Distancia calculada en km
  "clima_origen": {
    "temperatura": number,             // Grados Celsius
    "humedad": integer,                // Porcentaje (0-100)
    "presion": integer,                // hPa
    "visibilidad": integer,            // Metros
    "viento_velocidad": number,        // m/s
    "condicion": "string",             // Ej: "Clear", "Clouds", "Rain"
    "descripcion": "string"            // Descripción en español
  },
  "clima_destino": {                   // Clima del aeropuerto de destino
    "temperatura": number,             // Grados Celsius
    "humedad": integer,                // Porcentaje (0-100)
    "presion": integer,                // hPa
    "visibilidad": integer,            // Metros
    "viento_velocidad": number,        // m/s
    "condicion": "string",             // Ej: "Clear", "Clouds", "Rain"
    "descripcion": "string"            // Descripción en español
  },
  "metadata": {
    "aerolinea": "string",
    "ruta": "string",                  // Formato: "XXX → YYY"
    "origen_nombre": "string",
    "destino_nombre": "string",
    "fecha_partida": "string",         // ISO-8601
    "timestamp_prediccion": "string",  // ISO-8601
    "tiempo_respuesta_ms": integer,    // Tiempo de respuesta del ML Service
    "tiempo_cliente_ms": integer       // Tiempo total desde el cliente
  },
  "modo_mock": boolean                 // true si se usó modo mock
}
```

**Response Codes**:
- `200 OK`: Predicción exitosa
- `400 Bad Request`: Validación fallida
- `500 Internal Server Error`: Error interno del servidor
- `503 Service Unavailable`: Servicio ML no disponible

**Ejemplo de Error (400)**:
```json
{
  "error": "Validación fallida",
  "campos": {
    "origen": "El código de origen debe ser 3 letras mayúsculas (ej: GRU)",
    "destino": "El aeropuerto de destino es obligatorio"
  }
}
```

#### 2.1.2 POST /batch-predict

**Descripción**: Procesa un archivo CSV con múltiples vuelos y genera predicciones en lote.

**Content-Type**: `multipart/form-data`

**Form Data Parameters**:
| Parámetro | Tipo | Requerido | Descripción |
|-----------|------|-----------|-------------|
| `file` | File | ✅ Sí | Archivo CSV con vuelos |
| `batch_id` | String | ❌ No | ID de lote opcional (formato: BATCH-XXXXXX) |

**Formato CSV Esperado**:
```csv
aerolinea,origen,destino,fecha_partida
DL,ATL,JFK,2026-01-15T14:30:00
WN,LAX,ORD,2026-01-16T10:00:00
AA,SFO,MIA,2026-01-17T08:00:00
```

**Columnas**:
- `aerolinea`: REQUERIDO - Código IATA (2 letras)
- `origen`: REQUERIDO - Código IATA (3 letras)
- `destino`: REQUERIDO - Código IATA (3 letras)
- `fecha_partida`: OPCIONAL - ISO-8601

**Response Body (200 OK)**:
```json
{
  "total_predicciones": integer,
  "resultados": [
    {
      "aerolinea": "string",
      "origen": "string",
      "destino": "string",
      "fecha_partida": "string",
      "distancia_km": number,
      "prediccion": integer,
      "probabilidad_retraso": number,
      "confianza": number,
      "clima_origen": { /* WeatherDataDTO */ },
      "clima_destino": { /* WeatherDataDTO */ }
    }
  ]
}
```

**Response Codes**:
- `200 OK`: Procesamiento exitoso
- `400 Bad Request`: Archivo inválido o vacío
- `500 Internal Server Error`: Error al procesar

#### 2.1.3 GET /predictions

**Descripción**: Consulta predicciones almacenadas con paginación y filtros avanzados.

**Query Parameters**:
| Parámetro | Tipo | Requerido | Descripción |
|-----------|------|-----------|-------------|
| `fechaInicio` | Date | ❌ No | Fecha inicio (yyyy-MM-dd) |
| `fechaFin` | Date | ❌ No | Fecha fin (yyyy-MM-dd) |
| `aerolinea` | String | ❌ No | Código de aerolínea |
| `origen` | String | ❌ No | Código IATA origen |
| `destino` | String | ❌ No | Código IATA destino |
| `prediccion` | Integer | ❌ No | 0 = Puntual, 1 = Retrasado |
| `batchId` | String | ❌ No | ID de lote |
| `page` | Integer | ❌ No | Número de página (default: 0) |
| `size` | Integer | ❌ No | Tamaño de página (default: 20) |
| `sortBy` | String | ❌ No | Campo para ordenar (default: fechaPrediccion) |
| `sortDir` | String | ❌ No | Dirección: asc/desc (default: desc) |

**Response Body (200 OK)**:
```json
{
  "content": [
    {
      "id": integer,
      "aerolinea": "string",
      "origen": "string",
      "destino": "string",
      "fecha_partida": "string",
      "distancia_km": number,
      "prediccion": integer,
      "probabilidad": number,
      "confianza": number,
      "fecha_prediccion": "string",
      "batch_id": "string"
    }
  ],
  "totalElements": integer,
  "totalPages": integer,
  "currentPage": integer,
  "pageSize": integer,
  "hasNext": boolean,
  "hasPrevious": boolean
}
```

#### 2.1.4 GET /predictions/filters

**Descripción**: Obtiene listas de valores únicos para los filtros.

**Response Body (200 OK)**:
```json
{
  "aerolineas": ["DL", "WN", "AA", ...],
  "origenes": ["ATL", "JFK", "LAX", ...],
  "destinos": ["ATL", "JFK", "LAX", ...]
}
```

#### 2.1.5 GET /stats

**Descripción**: Retorna estadísticas agregadas de las predicciones almacenadas.

**Query Parameters**:
| Parámetro | Tipo | Requerido | Descripción |
|-----------|------|-----------|-------------|
| `inicio` | Date | ❌ No | Fecha inicio (yyyy-MM-dd) |
| `fin` | Date | ❌ No | Fecha fin (yyyy-MM-dd) |
| `batchId` | String | ❌ No | ID de lote para filtrar |

**Nota**: Si no se proporcionan fechas, retorna estadísticas del día actual. Si se proporciona `batchId`, ignora las fechas.

**Response Body (200 OK)**:
```json
{
  "total_predicciones": integer,
  "total_puntuales": integer,
  "total_retrasados": integer,
  "porcentaje_puntuales": number,
  "porcentaje_retrasados": number,
  "estadisticas_por_aerolinea": [
    {
      "aerolinea": "string",
      "aerolinea_nombre": "string",
      "total": integer,
      "puntuales": integer,
      "retrasados": integer,
      "porcentaje_retrasados": number
    }
  ],
  "estadisticas_por_aeropuerto_origen": [
    {
      "aeropuerto": "string",
      "aeropuerto_nombre": "string",
      "total": integer,
      "puntuales": integer,
      "retrasados": integer,
      "porcentaje_retrasados": number
    }
  ]
}
```

#### 2.1.6 GET /health

**Descripción**: Verifica el estado del backend

**Response Body (200 OK)**:
```json
{
  "status": "string",      // "UP" o "DOWN"
  "service": "string",     // "FlightOnTime Backend"
  "version": "string",     // "1.0.0"
  "timestamp": number      // Unix timestamp en milisegundos
}
```

#### 2.1.7 GET /docs

**Descripción**: Documentación automática de endpoints

**Response Body (200 OK)**:
```json
{
  "servicio": "string",
  "version": "string",
  "endpoints": {
    "predict": {
      "metodo": "string",
      "url": "string",
      "descripcion": "string",
      "parametros": {},
      "body_ejemplo": {}
    },
    "health": {
      "metodo": "string",
      "url": "string",
      "descripcion": "string"
    }
  }
}
```

---

### 2.2 ML Service API (Puerto 8001)

**Base URL**: `http://localhost:8001`

#### 2.2.1 POST /predict_internal

**Descripción**: Endpoint interno para predicción (llamado por backend)

**Headers Requeridos**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "aerolinea": "string",
  "origen": "string",
  "destino": "string",
  "fecha_partida": "string"
}
```

**Response Body (200 OK)**:
```json
{
  "prediccion": integer,               // 0 = Puntual, 1 = Retrasado
  "probabilidad_retraso": number,
  "confianza": number,
  "distancia_km": number,
  "clima_origen": {
    "temperatura": number,
    "humedad": integer,
    "presion": integer,
    "visibilidad": integer,
    "viento_velocidad": number,
    "condicion": "string",
    "descripcion": "string"
  },
  "clima_destino": {                   // Clima del aeropuerto de destino
    "temperatura": number,
    "humedad": integer,
    "presion": integer,
    "visibilidad": integer,
    "viento_velocidad": number,
    "condicion": "string",
    "descripcion": "string"
  },
  "metadata": {
    "aerolinea": "string",
    "ruta": "string",
    "origen_nombre": "string",
    "destino_nombre": "string",
    "fecha_partida": "string",
    "timestamp_prediccion": "string"
  }
}
```

**Response Codes**:
- `200 OK`: Predicción exitosa
- `400 Bad Request`: Aeropuerto no encontrado
- `500 Internal Server Error`: Error en predicción
- `503 Service Unavailable`: Modelo no disponible

#### 2.2.2 GET /airports

**Descripción**: Lista todos los aeropuertos disponibles

**Response Body (200 OK)**:
```json
{
  "total": integer,
  "aeropuertos": [
    {
      "codigo": "string",
      "nombre": "string",
      "lat": number,
      "lon": number
    }
  ]
}
```

#### 2.2.3 GET /health

**Descripción**: Health check del servicio ML

**Response Body (200 OK)**:
```json
{
  "status": "string",      // "healthy"
  "modelo": "string",      // "cargado"
  "timestamp": "string"    // ISO-8601
}
```

**Response Codes**:
- `200 OK`: Servicio saludable
- `503 Service Unavailable`: Modelo no disponible

---

## 3. TIPOS DE DATOS

### 3.1 Códigos IATA

**Formato**: 3 letras mayúsculas  
**Regex**: `^[A-Z]{3}$`  
**Ejemplos válidos**: `GRU`, `JFK`, `MEX`, `LHR`  
**Ejemplos inválidos**: `gru`, `JF`, `JFKK`, `123`

### 3.2 Códigos de Aerolínea

**Formato**: String con código IATA de 2 letras (NO numérico)  
**Ejemplos válidos**: `"DL"`, `"WN"`, `"AA"`, `"B6"`, `"UA"`  
**Ejemplos inválidos**: `"1"`, `"2"`, `"delta"`, `"DELTA"`

**Aerolíneas Soportadas por el Modelo ML** (15 aerolíneas):

El modelo `random_forest_v3.joblib` fue entrenado con las siguientes aerolíneas (códigos IATA):

| Código | Nombre Completo | Disponible en Backend |
|--------|----------------|---------------------|
| `9E` | Endeavor Air | ✅ |
| `AA` | American Airlines | ✅ |
| `AS` | Alaska Airlines | ✅ |
| `B6` | JetBlue Airways | ✅ |
| `DL` | Delta Air Lines | ✅ |
| `F9` | Frontier Airlines | ✅ |
| `G4` | Allegiant Air | ✅ |
| `HA` | Hawaiian Airlines | ✅ |
| `MQ` | Envoy Air | ✅ |
| `NK` | Spirit Airlines | ✅ |
| `OH` | PSA Airlines | ✅ |
| `OO` | SkyWest Airlines | ✅ |
| `UA` | United Airlines | ✅ |
| `WN` | Southwest Airlines | ✅ |
| `YX` | Republic Airways | ✅ |

⚠️ **IMPORTANTE**: 
- El modelo ML fue entrenado con estas 15 aerolíneas
- El backend valida que la aerolínea exista en su configuración
- Si una aerolínea no está en las clases del encoder del modelo, la predicción fallará
- Los códigos deben enviarse como strings (ej: `"DL"`), NO como números (`"1"`)

### 3.3 Fecha/Hora (ISO-8601)

**Formato**: `YYYY-MM-DDTHH:mm:ss` o `YYYY-MM-DDTHH:mm:ssZ`  
**Ejemplos válidos**:
- `2025-12-25T14:30:00`
- `2025-12-25T14:30:00Z`
- `2025-12-25T14:30:00-06:00`

### 3.4 Predicción

**Valores permitidos**: `0` (Puntual) o `1` (Retrasado)  
**Tipo**: Integer  
**Descripción**: Según alcance sugerido del proyecto

### 3.5 Probabilidad/Confianza

**Rango**: 0.0 - 1.0 (float)  
**Formato**: Hasta 4 decimales  
**Ejemplos**: `0.15`, `0.8523`, `1.0`

### 3.6 Distancia

**Unidad**: Kilómetros  
**Tipo**: Float  
**Rango**: 0.0 - 20000.0 (aproximadamente)  
**Formato**: Hasta 2 decimales

---

## 4. ESPECIFICACIÓN DETALLADA DE TRANSFORMACIONES Y CARACTERÍSTICAS DEL MODELO

### 4.1 Flujo de Transformación de Datos

```
┌─────────────────────────────────────────────────────────────┐
│ 1. ENTRADA API (PredictionRequestDTO)                       │
│    - aerolinea: "DL" (String IATA)                         │
│    - origen: "ATL" (String IATA)                           │
│    - destino: "JFK" (String IATA)                          │
│    - fecha_partida: "2026-01-15T14:30:00" (ISO-8601)      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. VALIDACIÓN BACKEND                                        │
│    - Validación Bean Validation                             │
│    - Validación de negocio (AirlineConfig)                  │
│    - Normalización a mayúsculas                             │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. PREPARACIÓN DE FEATURES (ML Service)                     │
│    - Extracción de fecha/hora                               │
│    - Cálculo de características temporales                  │
│    - Cálculo de distancia (Haversine)                       │
│    - Consulta de clima (OpenWeatherMap)                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. CARACTERÍSTICAS PARA EL MODELO (15 features)            │
│    Orden exacto requerido por el modelo:                    │
│    1. mes_sin (float)                                       │
│    2. mes_cos (float)                                       │
│    3. dia_semana_sin (float)                                │
│    4. dia_semana_cos (float)                                │
│    5. es_fin_de_semana (int: 0 o 1)                         │
│    6. MONTH (int: 1-12)                                     │
│    7. QUARTER (int: 1-4)                                    │
│    8. DAY_OF_MONTH (int: 1-31)                              │
│    9. DAY_OF_WEEK (int: 0-6)                                │
│    10. OP_UNIQUE_CARRIER (string → codificado)              │
│    11. ORIGIN (string → codificado)                         │
│    12. DEST (string → codificado)                           │
│    13. CRS_DEP_TIME (int: HHMM)                             │
│    14. CRS_ARR_TIME (int: HHMM)                             │
│    15. TAIL_NUM (string → codificado)                       │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. APLICACIÓN DE ENCODERS (LabelEncoder)                    │
│    - OP_UNIQUE_CARRIER: String → Integer                    │
│    - ORIGIN: String → Integer                               │
│    - DEST: String → Integer                                 │
│    - TAIL_NUM: String → Integer (con fallback)              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 6. PREDICCIÓN DEL MODELO                                    │
│    - model.predict_proba() → Probabilidades                 │
│    - model.predict() → Clase (0 o 1)                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 7. RESPUESTA (PredictionResponseDTO)                        │
│    - prediccion: 0 o 1                                      │
│    - probabilidad_retraso: 0.0-1.0                          │
│    - confianza: 0.0-1.0                                     │
│    - clima_origen, clima_destino                            │
│    - metadata                                               │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 Características del Modelo (Features) - Especificación Técnica Completa

El modelo `RandomForestClassifier v3` espera exactamente **15 características** en el orden especificado:

#### Feature 1-2: Codificación Cíclica del Mes

**Propósito**: Capturar la periodicidad anual (efectos estacionales)

| Feature | Tipo | Rango | Fórmula | Ejemplo |
|---------|------|-------|---------|---------|
| `mes_sin` | Float | [-1.0, 1.0] | `sin(2π * month / 12)` | Para enero (1): `sin(2π * 1 / 12) ≈ 0.5` |
| `mes_cos` | Float | [-1.0, 1.0] | `cos(2π * month / 12)` | Para enero (1): `cos(2π * 1 / 12) ≈ 0.866` |

**Justificación**: La codificación cíclica permite que el modelo entienda que diciembre (12) y enero (1) están cerca temporalmente.

#### Feature 3-4: Codificación Cíclica del Día de la Semana

**Propósito**: Capturar la periodicidad semanal

| Feature | Tipo | Rango | Fórmula | Ejemplo |
|---------|------|-------|---------|---------|
| `dia_semana_sin` | Float | [-1.0, 1.0] | `sin(2π * day_of_week / 7)` | Para lunes (0): `sin(0) = 0.0` |
| `dia_semana_cos` | Float | [-1.0, 1.0] | `cos(2π * day_of_week / 7)` | Para lunes (0): `cos(0) = 1.0` |

**Nota**: `day_of_week` usa Python estándar: 0=Lunes, 1=Martes, ..., 6=Domingo

#### Feature 5: Indicador de Fin de Semana

| Feature | Tipo | Valores | Fórmula | Descripción |
|---------|------|---------|---------|-------------|
| `es_fin_de_semana` | Integer | 0 o 1 | `1 if day_of_week >= 5 else 0` | Sábado (5) y Domingo (6) = 1 |

#### Feature 6-9: Características Temporales Directas

| Feature | Tipo | Rango | Descripción | Ejemplo |
|---------|------|-------|-------------|---------|
| `MONTH` | Integer | 1-12 | Mes del año | Enero = 1, Diciembre = 12 |
| `QUARTER` | Integer | 1-4 | Trimestre | Q1 (Ene-Mar) = 1, Q4 (Oct-Dic) = 4 |
| `DAY_OF_MONTH` | Integer | 1-31 | Día del mes | 1-31 |
| `DAY_OF_WEEK` | Integer | 0-6 | Día de la semana | Lunes = 0, Domingo = 6 |

**Fórmula de QUARTER**: `(MONTH - 1) // 3 + 1`

#### Feature 10-12: Características Categóricas (Codificadas con LabelEncoder)

**Procesamiento**:
1. Se recibe como string (código IATA)
2. Se normaliza a mayúsculas
3. Se aplica `LabelEncoder` para convertir a integer
4. Si el valor no está en las clases del encoder → Error (excepto para TAIL_NUM que tiene fallback)

| Feature | Tipo Entrada | Tipo Salida | Ejemplo Entrada | Ejemplo Salida |
|---------|-------------|-------------|-----------------|----------------|
| `OP_UNIQUE_CARRIER` | String (IATA 2 letras) | Integer (codificado) | `"DL"` → `3` | Mapeo del encoder |
| `ORIGIN` | String (IATA 3 letras) | Integer (codificado) | `"ATL"` → `15` | Mapeo del encoder |
| `DEST` | String (IATA 3 letras) | Integer (codificado) | `"JFK"` → `120` | Mapeo del encoder |

⚠️ **IMPORTANTE**: Si un código no está en las clases del encoder (no visto durante entrenamiento), la predicción fallará con error 400 o 500, excepto para `TAIL_NUM` que tiene un fallback.

**Aeropuertos Soportados**: 397 aeropuertos (ver `model_v3_info.json` para lista completa)

#### Feature 13-14: Horas Programadas

| Feature | Tipo | Formato | Descripción | Fórmula | Ejemplo |
|---------|------|---------|-------------|---------|---------|
| `CRS_DEP_TIME` | Integer | HHMM | Hora programada de salida | `hour * 100 + minute` | 14:30 → 1430 |
| `CRS_ARR_TIME` | Integer | HHMM | Hora programada de llegada | Calculada desde distancia | Ver cálculo abajo |

**Cálculo de `CRS_ARR_TIME`**:
```
tiempo_vuelo_horas = distancia_km / 800.0  # Velocidad promedio: 800 km/h
tiempo_vuelo_minutos = int(tiempo_vuelo_horas * 60)
total_minutos = departure_hour * 60 + departure_minute + tiempo_vuelo_minutos
arrival_hour = (total_minutos // 60) % 24
arrival_minute = total_minutos % 60
CRS_ARR_TIME = arrival_hour * 100 + arrival_minute
```

⚠️ **Nota**: La velocidad de 800 km/h es una estimación simplificada. Para vuelos reales, podría usarse una tabla de tiempos de vuelo por ruta.

#### Feature 15: Número de Cola del Avión

| Feature | Tipo Entrada | Tipo Salida | Descripción | Fallback |
|---------|-------------|-------------|-------------|----------|
| `TAIL_NUM` | String | Integer (codificado) | Número de registro del avión | Si no está en clases, usa primera clase del encoder (índice 0) |

**Formato inicial**: `"{AEROLINEA}001"` (ej: `"DL001"`, `"AA001"`)

**Fallback**: Si el valor generado no está en las clases del encoder, se usa el primer valor del encoder (índice 0). Esta es la única feature con fallback automático.

### 4.3 Orden de Features - CRÍTICO

⚠️ **ADVERTENCIA**: El modelo requiere que las características estén en este orden EXACTO. El código reordena automáticamente las columnas del DataFrame antes de la predicción.

**Orden Requerido**:
1. `mes_sin`
2. `mes_cos`
3. `dia_semana_sin`
4. `dia_semana_cos`
5. `es_fin_de_semana`
6. `MONTH`
7. `QUARTER`
8. `DAY_OF_MONTH`
9. `DAY_OF_WEEK`
10. `OP_UNIQUE_CARRIER` (codificado)
11. `ORIGIN` (codificado)
12. `DEST` (codificado)
13. `CRS_DEP_TIME`
14. `CRS_ARR_TIME`
15. `TAIL_NUM` (codificado)

### 4.4 Validación de Features Faltantes

**Comportamiento Actual**:
- Si falta una feature: Se rellena con valor `0` (⚠️ puede distorsionar predicción)
- Si hay features extras: Se ignoran después de reordenar

**Recomendación**: Validar que todas las features estén presentes antes de la predicción.

---

## 5. ESPECIFICACIÓN DETALLADA DE PARÁMETROS DE SALIDA

### 5.1 Estructura Completa de Respuesta

```json
{
  "prediccion": integer,
  "probabilidad_retraso": number,
  "confianza": number,
  "distancia_km": number,
  "clima_origen": WeatherDataDTO,
  "clima_destino": WeatherDataDTO,
  "metadata": MetadataObject
}
```

### 5.2 Campos de Predicción

#### prediccion

| Propiedad | Valor |
|-----------|-------|
| **Tipo** | Integer |
| **Valores** | `0` (Puntual) o `1` (Retrasado) |
| **Fuente** | `model.predict(features_df)[0]` |
| **Umbral** | 0.5 (implícito en `predict()`) |
| **Descripción** | Clasificación binaria: 0 si `probabilidad_retraso < 0.5`, 1 si `>= 0.5` |

#### probabilidad_retraso

| Propiedad | Valor |
|-----------|-------|
| **Tipo** | Float (Double) |
| **Rango** | [0.0, 1.0] |
| **Precisión** | 4 decimales |
| **Fuente** | `model.predict_proba(features_df)[0][1]` (probabilidad de clase 1) |
| **Descripción** | Probabilidad de que el vuelo se retrase |
| **Ejemplo** | `0.1523` = 15.23% de probabilidad de retraso |

#### confianza

| Propiedad | Valor |
|-----------|-------|
| **Tipo** | Float (Double) |
| **Rango** | [0.0, 1.0] |
| **Precisión** | 4 decimales |
| **Fuente** | `max(model.predict_proba(features_df)[0])` |
| **Descripción** | Máxima probabilidad entre ambas clases (confianza en la predicción) |
| **Cálculo** | `max(prob_clase_0, prob_clase_1)` |
| **Ejemplo** | Si `prob_retraso = 0.15`, entonces `confianza = max(0.85, 0.15) = 0.85` |

### 5.3 Campo distancia_km

| Propiedad | Valor |
|-----------|-------|
| **Tipo** | Float (Double) |
| **Unidad** | Kilómetros |
| **Rango** | 0.0 - ~20,000.0 (dependiendo de la ruta) |
| **Precisión** | 2 decimales |
| **Método de Cálculo** | Fórmula de Haversine |
| **Fuente** | Coordenadas lat/lon de aeropuertos desde diccionario |

**Fórmula de Haversine**:
```
a = sin²(Δlat/2) + cos(lat1) * cos(lat2) * sin²(Δlon/2)
c = 2 * atan2(√a, √(1-a))
distancia = R * c  (donde R = 6371 km, radio de la Tierra)
```

### 5.4 Estructura WeatherDataDTO (clima_origen y clima_destino)

```json
{
  "temperatura": number,        // Grados Celsius (SI)
  "humedad": integer,           // Porcentaje (0-100)
  "presion": integer,           // Hectopascales (hPa)
  "visibilidad": integer,       // Metros (SI)
  "viento_velocidad": number,   // Metros por segundo (m/s) (SI)
  "condicion": "string",        // Condición principal
  "descripcion": "string"       // Descripción en español
}
```

**Especificación Detallada**:

| Campo | Tipo | Unidad | Rango | Fuente | Ejemplo |
|-------|------|--------|-------|--------|---------|
| `temperatura` | Float | °C | Típicamente -50 a 50 | OpenWeatherMap API (`main.temp`) | `20.5` |
| `humedad` | Integer | % | 0-100 | OpenWeatherMap API (`main.humidity`) | `65` |
| `presion` | Integer | hPa | Típicamente 900-1100 | OpenWeatherMap API (`main.pressure`) | `1013` |
| `visibilidad` | Integer | m | 0-100000+ | OpenWeatherMap API (`visibility`) | `10000` |
| `viento_velocidad` | Float | m/s | 0-100+ | OpenWeatherMap API (`wind.speed`) | `5.2` |
| `condicion` | String | - | Valores: "Clear", "Clouds", "Rain", "Snow", "Mist", etc. | OpenWeatherMap API (`weather[0].main`) | `"Clear"` |
| `descripcion` | String | - | Descripción legible | OpenWeatherMap API (`weather[0].description`, lang=es) | `"cielo claro"` |

**Fallback si OpenWeatherMap falla**:
```json
{
  "temperatura": 20.0,
  "humedad": 60,
  "presion": 1013,
  "visibilidad": 10000,
  "viento_velocidad": 5.0,
  "condicion": "Clear",
  "descripcion": "cielo claro"
}
```

### 5.5 Estructura metadata

```json
{
  "aerolinea": "string",              // Código IATA original
  "aerolinea_nombre": "string",       // Nombre completo (ej: "Delta Air Lines")
  "ruta": "string",                   // Formato: "XXX → YYY"
  "origen_nombre": "string",          // Nombre del aeropuerto de origen
  "origen_ciudad": "string",          // Ciudad del aeropuerto de origen
  "destino_nombre": "string",         // Nombre del aeropuerto de destino
  "destino_ciudad": "string",         // Ciudad del aeropuerto de destino
  "fecha_partida": "string",          // ISO-8601 (original o actual)
  "timestamp_prediccion": "string",   // ISO-8601 (timestamp de la predicción)
  "tiempo_respuesta_ms": integer      // Tiempo de respuesta del ML Service (ms)
}
```

**Campos Agregados por el Backend**:
- `aerolinea_nombre`: Se obtiene de `AirlineConfig.getNombreAerolinea()`
- `origen_nombre`, `origen_ciudad`: Se obtienen de `GeoUtils.getAirportName()` y `GeoUtils.getAirportCity()`
- `destino_nombre`, `destino_ciudad`: Igual que origen
- `tiempo_respuesta_ms`: Tiempo medido desde la llamada al ML Service hasta la respuesta

---

## 6. CÓDIGOS DE ESTADO HTTP

| Código | Significado              | Cuándo se usa                                    |
|--------|--------------------------|--------------------------------------------------|
| 200    | OK                       | Operación exitosa                                |
| 400    | Bad Request              | Validación fallida o datos inválidos             |
| 404    | Not Found                | Endpoint no existe                               |
| 500    | Internal Server Error    | Error inesperado en el servidor                  |
| 503    | Service Unavailable      | Servicio dependiente no disponible               |

---

## 5. REGLAS DE NEGOCIO

### 5.1 Validaciones Obligatorias

1. **Aeropuerto de origen y destino deben ser diferentes**
   - Si `origen == destino` → Error 400

2. **Códigos IATA deben existir en el diccionario**
   - Si código no existe → Error 400 con mensaje descriptivo

3. **Fecha de partida debe ser futura** (opcional, no implementado actualmente)
   - Si `fecha_partida < now()` → Warning (no error)

### 5.2 Cálculo de Distancia

- **Método**: Fórmula de Haversine
- **Entrada**: Coordenadas lat/lon de origen y destino
- **Salida**: Distancia en kilómetros (redondeada a 2 decimales)
- **Responsable**: ML Service

### 5.3 Integración Meteorológica

- **API**: OpenWeatherMap
- **Endpoint**: `/data/2.5/weather`
- **Parámetros**: lat, lon, appid, units=metric, lang=es
- **Fallback**: Si la API falla, usar valores por defecto:
  ```json
  {
    "temperatura": 20.0,
    "humedad": 60,
    "presion": 1013,
    "visibilidad": 10000,
    "viento_velocidad": 5.0,
    "condicion": "Clear",
    "descripcion": "cielo claro"
  }
  ```

### 5.4 Modo Mock

- **Activación**: Query parameter `?mock=true`
- **Comportamiento**: 
  - No llama al ML Service
  - Retorna respuesta estática predefinida
  - Siempre predice "Puntual" con probabilidad 0.15
  - Usa clima mock
- **Uso**: Pruebas, demos, QA

---

## 6. EJEMPLOS DE INTEGRACIÓN

### 6.1 Ejemplo Completo de Request/Response

**Request**:
```json
{
  "aerolinea": "DL",
  "origen": "ATL",
  "destino": "JFK",
  "fecha_partida": "2026-01-15T14:30:00"
}
```

**Response (200 OK)**:
```json
{
  "prediccion": 0,
  "probabilidad_retraso": 0.1523,
  "confianza": 0.8477,
  "distancia_km": 1208.45,
  "clima_origen": {
    "temperatura": 12.5,
    "humedad": 65,
    "presion": 1015,
    "visibilidad": 16093,
    "viento_velocidad": 3.2,
    "condicion": "Clear",
    "descripcion": "cielo claro"
  },
  "clima_destino": {
    "temperatura": 5.0,
    "humedad": 70,
    "presion": 1018,
    "visibilidad": 16093,
    "viento_velocidad": 4.5,
    "condicion": "Clouds",
    "descripcion": "muy nuboso"
  },
  "metadata": {
    "aerolinea": "DL",
    "aerolinea_nombre": "Delta Air Lines",
    "ruta": "ATL → JFK",
    "origen_nombre": "Hartsfield-Jackson Atlanta International Airport",
    "origen_ciudad": "Atlanta",
    "destino_nombre": "John F. Kennedy International Airport",
    "destino_ciudad": "New York",
    "fecha_partida": "2026-01-15T14:30:00",
    "timestamp_prediccion": "2026-01-08T10:23:45.123Z",
    "tiempo_respuesta_ms": 1245
  }
}
```

### 6.2 JavaScript (Fetch API)

```javascript
const requestData = {
  aerolinea: "DL",  // Delta Air Lines (código IATA, NO numérico)
  origen: "ATL",
  destino: "LAX",
  fecha_partida: "2026-01-15T14:30:00"
};

fetch('http://localhost:8080/api/predict', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(requestData)
})
  .then(response => {
    if (!response.ok) {
      return response.json().then(err => Promise.reject(err));
    }
    return response.json();
  })
  .then(data => {
    console.log('Predicción:', data.prediccion === 0 ? 'Puntual' : 'Retrasado');
    console.log('Probabilidad de retraso:', (data.probabilidad_retraso * 100).toFixed(2) + '%');
    console.log('Confianza:', (data.confianza * 100).toFixed(2) + '%');
    console.log('Distancia:', data.distancia_km.toFixed(2), 'km');
  })
  .catch(error => console.error('Error:', error));
```

### 6.3 Python (requests)

```python
import requests
from datetime import datetime

url = "http://localhost:8080/api/predict"
payload = {
    "aerolinea": "WN",  # Southwest Airlines (código IATA)
    "origen": "ORD",
    "destino": "MIA",
    "fecha_partida": "2026-01-20T08:00:00"
}

try:
    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()  # Lanza excepción si hay error HTTP
    
    data = response.json()
    print(f"Predicción: {'Puntual' if data['prediccion'] == 0 else 'Retrasado'}")
    print(f"Probabilidad de retraso: {data['probabilidad_retraso'] * 100:.2f}%")
    print(f"Confianza: {data['confianza'] * 100:.2f}%")
    print(f"Distancia: {data['distancia_km']:.2f} km")
    print(f"Clima origen - {data['clima_origen']['condicion']}: {data['clima_origen']['descripcion']}")
    
except requests.exceptions.RequestException as e:
    print(f"Error en la petición: {e}")
    if hasattr(e.response, 'json'):
        print(f"Detalle: {e.response.json()}")
```

### 6.4 cURL

```bash
curl -X POST http://localhost:8080/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "aerolinea": "AA",
    "origen": "JFK",
    "destino": "SFO",
    "fecha_partida": "2026-02-01T10:00:00"
  }'
```

**Ejemplo con manejo de errores**:
```bash
curl -X POST http://localhost:8080/api/predict \
  -H "Content-Type: application/json" \
  -w "\nHTTP Status: %{http_code}\n" \
  -d '{
    "aerolinea": "DL",
    "origen": "ATL",
    "destino": "JFK",
    "fecha_partida": "2026-02-01T10:00:00"
  }' \
  | jq '.'  # Formatear JSON (requiere jq instalado)
```

### 6.5 Java (Spring WebClient)

```java
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

WebClient webClient = WebClient.builder()
    .baseUrl("http://localhost:8080")
    .build();

PredictionRequestDTO request = PredictionRequestDTO.builder()
    .aerolinea("WN")  // Southwest Airlines (código IATA)
    .origen("LAS")
    .destino("PHX")
    .fechaPartida("2026-02-05T12:00:00")
    .build();

try {
    PredictionResponseDTO response = webClient.post()
        .uri("/api/predict")
        .bodyValue(request)
        .retrieve()
        .bodyToMono(PredictionResponseDTO.class)
        .timeout(Duration.ofSeconds(10))
        .block();
    
    System.out.println("Predicción: " + 
        (response.getPrediccion() == 0 ? "Puntual" : "Retrasado"));
    System.out.println("Probabilidad retraso: " + 
        String.format("%.2f%%", response.getProbabilidadRetraso() * 100));
    System.out.println("Distancia: " + 
        String.format("%.2f km", response.getDistanciaKm()));
        
} catch (Exception e) {
    System.err.println("Error: " + e.getMessage());
}
```

### 6.6 Ejemplo de Error de Validación (400 Bad Request)

**Request inválido**:
```json
{
  "aerolinea": "DL",
  "origen": "ATL",
  "destino": "ATL",  // ❌ ERROR: origen y destino son iguales
  "fecha_partida": "2026-01-15T14:30:00"
}
```

**Response (400)**:
```json
{
  "timestamp": "2026-01-08T10:23:45.123Z",
  "status": 400,
  "error": "Bad Request",
  "message": "El aeropuerto de origen y destino no pueden ser el mismo.",
  "path": "/api/predict"
}
```

**Otro ejemplo de error**:
```json
{
  "aerolinea": "XX",  // ❌ ERROR: Aerolínea no válida
  "origen": "ATL",
  "destino": "JFK"
}
```

**Response (400)**:
```json
{
  "timestamp": "2026-01-08T10:23:45.123Z",
  "status": 400,
  "error": "Bad Request",
  "message": "Aerolínea no válida. Códigos válidos: 9E, AA, AS, B6, DL, F9, G4, HA, MQ, NK, OH, OO, UA, WN, YX",
  "path": "/api/predict"
}
```

---

## 7. VERSIONADO

**Estrategia de versionado**: Semantic Versioning (SemVer)

- **MAJOR**: Cambios incompatibles en la API
- **MINOR**: Nuevas funcionalidades compatibles
- **PATCH**: Correcciones de bugs

**Versión actual**: 2.0.0

**Historial de cambios**:

### v2.0.0 (2026-01-08) - ACTUALIZACIÓN MAYOR
- 🔄 **BREAKING CHANGE**: Clarificación de que `aerolinea` es código IATA (String 2 letras), NO numérico
- 📚 Especificación detallada de las 15 características del modelo ML
- 📚 Documentación completa del flujo de transformación de datos
- 📚 Especificación técnica de todos los encoders y transformaciones
- 📚 Descripción detallada de fórmulas de cálculo (Haversine, codificación cíclica, etc.)
- 📚 Especificación completa de parámetros de salida con rangos y ejemplos
- 📚 Documentación de estructura WeatherDataDTO completa
- 📚 Especificación de metadata con todos los campos agregados por backend
- 📚 Documentación de aerolíneas soportadas (15 aerolíneas del modelo)
- 🔄 Cambio MAJOR (clarificación importante de formato de entrada)

### v1.1.0 (2026-01-02)
- ✨ Agregado campo `clima_destino` en respuestas
- ✨ Agregados campos `tiempo_respuesta_ms` y `tiempo_cliente_ms` en metadata
- 📚 Documentada sección de Internacionalización y Unidades
- 📚 Documentadas conversiones automáticas de unidades
- 🔄 Cambio MINOR (nuevas funcionalidades compatibles)

### v1.0.0 (2025-12-25)
- 🎉 Versión inicial del contrato
- ✅ Definición de endpoints Backend y ML Service
- ✅ Especificación de tipos de datos
- ✅ Reglas de negocio y validaciones
- ✅ Ejemplos de integración

**Cambios futuros**:
- Si se agrega un campo opcional → MINOR
- Si se cambia el tipo de un campo → MAJOR
- Si se corrige un bug → PATCH

---

## 8. SEGURIDAD

### 8.1 Actual (Desarrollo)

- ✅ CORS habilitado para todos los orígenes (`*`)
- ✅ Validación de entrada en DTOs
- ✅ Sanitización de códigos IATA (regex)

### 8.2 Recomendaciones para Producción

- [ ] Implementar autenticación (JWT, OAuth2)
- [ ] Restringir CORS a dominios específicos
- [ ] Rate limiting para prevenir abuso
- [ ] HTTPS obligatorio
- [ ] Validación de API keys
- [ ] Logging de auditoría

---

## 9. INTERNACIONALIZACIÓN Y UNIDADES

### 9.1 Idiomas Soportados

El frontend soporta dos idiomas:

- **Español (es)**: Idioma por defecto
- **Inglés (en)**: Idioma alternativo

**Cambio de idioma**: El usuario puede cambiar el idioma desde el panel de configuración en el frontend.

### 9.2 Sistema de Unidades

El sistema soporta dos conjuntos de unidades:

#### Sistema Internacional (SI) - Por defecto con Español

| Magnitud | Unidad | Símbolo |
|----------|--------|---------|
| Distancia | Kilómetros | km |
| Temperatura | Celsius | °C |
| Velocidad del viento | Metros por segundo | m/s |
| Visibilidad | Metros | m |

#### Sistema Imperial - Por defecto con Inglés

| Magnitud | Unidad | Símbolo |
|----------|--------|---------|
| Distancia | Millas | mi |
| Temperatura | Fahrenheit | °F |
| Velocidad del viento | Millas por hora | mph |
| Visibilidad | Pies | ft |

### 9.3 Conversiones Automáticas

**Fórmulas de conversión**:

```javascript
// Distancia
km_to_miles = km * 0.621371

// Temperatura
celsius_to_fahrenheit = (celsius * 9/5) + 32

// Velocidad del viento
ms_to_mph = ms * 2.23694

// Visibilidad
meters_to_feet = meters * 3.28084
```

### 9.4 Comportamiento del Frontend

- Al cambiar a **Español**, automáticamente cambia a unidades **SI**
- Al cambiar a **Inglés**, automáticamente cambia a unidades **Imperial**
- El usuario puede personalizar las unidades independientemente del idioma

### 9.5 Formato de Respuesta del Backend

⚠️ **IMPORTANTE**: El backend y ML service **SIEMPRE** retornan valores en **Sistema Internacional (SI)**:

- Distancia en **kilómetros**
- Temperatura en **Celsius**
- Velocidad del viento en **m/s**
- Visibilidad en **metros**

La conversión a unidades imperiales se realiza **únicamente en el frontend** para visualización.

---

## 10. PERFORMANCE

### 10.1 Tiempos de Respuesta Esperados

| Endpoint           | Tiempo Promedio | Timeout |
|--------------------|-----------------|---------|
| POST /predict      | 500-2000ms      | 10s     |
| POST /predict?mock | 50-100ms        | 5s      |
| GET /health        | 10-50ms         | 3s      |
| GET /airports      | 10-30ms         | 3s      |

### 10.2 Límites

- **Tamaño máximo de request**: 1 MB
- **Tamaño máximo de response**: 5 MB
- **Requests concurrentes**: Sin límite (depende del hardware)

---

## 11. INFORMACIÓN TÉCNICA DEL MODELO ML

### 11.1 Especificaciones del Modelo

| Propiedad | Valor |
|-----------|-------|
| **Archivo del Modelo** | `random_forest_v3.joblib` |
| **Tipo de Modelo** | `RandomForestClassifier` (scikit-learn) |
| **Número de Árboles** | 98 (`n_estimators=98`) |
| **Profundidad Máxima** | 22 (`max_depth=22`) |
| **Random State** | 42 |
| **Número de Features** | 15 |
| **Tamaño del Archivo** | ~547 MB |
| **Tamaño en Memoria** | ~1.4 GB (después de cargar) |
| **Tiempo de Carga** | ~40 segundos (al iniciar el servicio) |
| **Tiempo de Inferencia** | ~32 ms por predicción |
| **Throughput Teórico** | ~20,000 predicciones/segundo |

### 11.2 Encoders Incluidos en el Modelo

El modelo incluye 4 `LabelEncoder` para características categóricas:

1. **OP_UNIQUE_CARRIER Encoder**
   - Codifica códigos IATA de aerolíneas (2 letras) → Integer
   - Clases: 15 aerolíneas (9E, AA, AS, B6, DL, F9, G4, HA, MQ, NK, OH, OO, UA, WN, YX)

2. **ORIGIN Encoder**
   - Codifica códigos IATA de aeropuertos de origen (3 letras) → Integer
   - Clases: 397 aeropuertos

3. **DEST Encoder**
   - Codifica códigos IATA de aeropuertos de destino (3 letras) → Integer
   - Clases: 397 aeropuertos

4. **TAIL_NUM Encoder**
   - Codifica números de cola de aviones → Integer
   - Tiene fallback automático si el valor no está en las clases

⚠️ **IMPORTANTE**: Si un valor no está en las clases del encoder (excepto TAIL_NUM), la predicción fallará.

### 11.3 Carga y Validación del Modelo

**Proceso de Carga**:
1. Al iniciar el ML Service, se carga `random_forest_v3.joblib`
2. Se extrae el diccionario con:
   - `model`: El RandomForestClassifier
   - `encoders`: Diccionario de LabelEncoders
   - `features`: Lista de nombres de features en orden
3. Si el modelo no carga → El servicio retorna 503 en todas las predicciones
4. Health check valida que el modelo esté cargado

**Validación en Runtime**:
- Se verifica que todas las features esperadas estén presentes
- Se reordenan las columnas según el orden esperado
- Se aplican los encoders antes de la predicción
- Se valida que las probabilidades sean válidas (0-1, no NaN)

### 11.4 Limitaciones Conocidas

1. **Categorías Desconocidas**:
   - Si se envía una aerolínea o aeropuerto no visto durante el entrenamiento, falla
   - Recomendación: Validar en backend antes de enviar al ML Service

2. **Cálculo Simplificado de Tiempo de Vuelo**:
   - Se asume velocidad constante de 800 km/h
   - No considera condiciones meteorológicas para el cálculo
   - Recomendación: Usar tabla de tiempos de vuelo por ruta

3. **Features Faltantes**:
   - Si falta una feature, se rellena con 0
   - Esto puede distorsionar la predicción
   - Recomendación: Validar features antes de predicción

4. **TAIL_NUM**:
   - No se proporciona en la API, se genera automáticamente
   - Usa formato `{AEROLINEA}001` como fallback
   - Puede no ser representativo del avión real

### 11.5 Métricas de Performance

**Mediciones Observadas** (según auditoría):
- **Tiempo de Respuesta Total**: 500-2000ms (incluye clima y procesamiento)
- **Tiempo de Inferencia del Modelo**: ~32ms
- **Tiempo de Consulta de Clima**: 200-1500ms (depende de OpenWeatherMap)
- **Tiempo de Procesamiento**: 50-200ms (feature engineering, encoders)

**Factores que Afectan Performance**:
- Latencia de red hacia OpenWeatherMap API
- Tiempo de carga del modelo al iniciar (solo una vez)
- Tamaño del modelo en memoria (~1.4 GB)

---

## 12. DIAGRAMA DE FLUJO COMPLETO

```
Cliente
  │
  │ POST /api/predict
  │ {
  │   "aerolinea": "DL",
  │   "origen": "ATL",
  │   "destino": "JFK",
  │   "fecha_partida": "2026-01-15T14:30:00"
  │ }
  ▼
┌─────────────────────────────────────────────┐
│ Backend (Spring Boot)                       │
│ 1. Validación Bean Validation               │
│ 2. Validación de negocio (AirlineConfig)    │
│ 3. Normalización a mayúsculas               │
└──────────────┬──────────────────────────────┘
               │
               │ POST /predict_internal
               │ (mismo JSON)
               ▼
┌─────────────────────────────────────────────┐
│ ML Service (FastAPI)                        │
│                                             │
│ 1. Validar aeropuertos en diccionario      │
│ 2. Calcular distancia (Haversine)          │
│    distancia_km = 1208.45                   │
│                                             │
│ 3. Consultar clima (origen y destino)      │
│    └─ OpenWeatherMap API                    │
│       └─ Fallback si falla                  │
│                                             │
│ 4. Preparar features (15 características)   │
│    - Extraer fecha/hora                     │
│    - Calcular características temporales    │
│    - Aplicar codificación cíclica           │
│    - Calcular CRS_DEP_TIME, CRS_ARR_TIME   │
│                                             │
│ 5. Aplicar encoders (LabelEncoder)         │
│    - OP_UNIQUE_CARRIER: "DL" → 3           │
│    - ORIGIN: "ATL" → 15                     │
│    - DEST: "JFK" → 120                      │
│    - TAIL_NUM: "DL001" → 42                 │
│                                             │
│ 6. Reordenar features según modelo         │
│                                             │
│ 7. Predecir con modelo                     │
│    - model.predict_proba() → [0.8477, 0.1523]
│    - model.predict() → 0                    │
│                                             │
│ 8. Construir respuesta                     │
│    - prediccion: 0                          │
│    - probabilidad_retraso: 0.1523           │
│    - confianza: 0.8477                      │
└──────────────┬──────────────────────────────┘
               │
               │ PredictionResponseDTO
               │ (JSON)
               ▼
┌─────────────────────────────────────────────┐
│ Backend (Spring Boot)                       │
│ 1. Enriquecer metadata                      │
│    - Agregar nombres de aeropuertos         │
│    - Agregar tiempo_respuesta_ms            │
│ 2. Guardar en BD (PredictionHistory)        │
│ 3. Retornar respuesta al cliente            │
└──────────────┬──────────────────────────────┘
               │
               │ PredictionResponseDTO
               │ (JSON completo)
               ▼
            Cliente
```

---

## 13. NOTAS TÉCNICAS IMPORTANTES

### 13.1 Formato de Códigos IATA

⚠️ **CRÍTICO**: Los códigos IATA deben enviarse como **strings**, no como números.

**CORRECTO**:
```json
{
  "aerolinea": "DL",  // String con código IATA
  "origen": "ATL"     // String con código IATA
}
```

**INCORRECTO**:
```json
{
  "aerolinea": 1,     // ❌ NO usar números
  "origen": "ATL"
}
```

### 13.2 Normalización Automática

- El backend normaliza automáticamente los códigos a mayúsculas
- `"dl"` → `"DL"`, `"atl"` → `"ATL"`
- Pero es recomendable enviar en mayúsculas desde el cliente

### 13.3 Manejo de Fechas

- Si `fecha_partida` es `null` o inválida → Se usa fecha/hora actual del servidor
- El timezone se maneja según la configuración del servidor
- Se recomienda siempre enviar en UTC (`Z` al final)

### 13.4 Precisión de Números

- `probabilidad_retraso` y `confianza`: Redondeados a 4 decimales
- `distancia_km`: Redondeado a 2 decimales
- `temperatura`, `viento_velocidad`: Precisión del proveedor (OpenWeatherMap)

### 13.5 Clima y Fallbacks

- El clima se consulta en tiempo real de OpenWeatherMap
- Si falla la consulta, se usan valores por defecto (ver sección 5.3)
- El clima NO se usa como feature del modelo, solo se retorna al cliente
- Clima se consulta tanto para origen como para destino

### 13.6 Persistencia en Base de Datos

- Todas las predicciones se guardan en PostgreSQL (tabla `prediction_history`)
- Si falla el guardado, la predicción aún se retorna (no falla la request)
- El guardado es asíncrono y no afecta el tiempo de respuesta

### 13.7 Timeouts

- Timeout del ML Service: 10 segundos (configurable)
- Timeout de OpenWeatherMap API: 5 segundos (interno)
- Si el ML Service no responde en 10s → Error 502 Bad Gateway

---

## 14. SOPORTE Y CONTACTO

### 14.1 Recursos de Documentación

**Documentación Automática**:
- Backend API Docs: http://localhost:8080/api/docs

**Health Checks**:
- Backend: http://localhost:8080/api/health
- ML Service: http://localhost:8001/health

**Endpoints Utilitarios**:
- Lista de Aeropuertos: http://localhost:8001/airports

### 14.2 Información del Contrato

**Equipo de Desarrollo**: Oracle ONE  
**Versión del Documento**: 2.0.0  
**Última Actualización**: 2026-01-08  
**Basado en**: 
- Auditoría Técnica Detallada (2025-01-08)
- Auditoría Ejecutiva (2025-01-08)
- Revisión de código fuente (backend y ml-service)
- Análisis del modelo ML (random_forest_v3.joblib)

### 14.3 Referencias

- **Código Fuente**: Ver repositorio del proyecto
- **Modelo ML**: `ml-service/random_forest_v3.joblib`
- **Información del Modelo**: `ml-service/model_v3_info.json`
- **Auditorías**: 
  - `AUDITORIA_TECNICA_DETALLADA.md`
  - `AUDITORIA_EJECUTIVA.md`

---

**FIN DEL CONTRATO DE INTEGRACIÓN**
