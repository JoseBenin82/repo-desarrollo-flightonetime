# ============================================================================
# ARQUITECTURA DE SOFTWARE - FLIGHTONTIME
# ============================================================================
# Documento Técnico de Arquitectura del Sistema
# Oracle Enterprise Partner | Sistema de Misión Crítica
# Versión 1.0.0 - Actualizado con todas las funcionalidades
# ============================================================================

![Versión](https://img.shields.io/badge/Versión-1.0.0-blue)
![Arquitectura](https://img.shields.io/badge/Arquitectura-Microservicios-green)
![Java](https://img.shields.io/badge/Java-17-orange)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)

## 📋 Tabla de Contenidos

1. [Visión General](#-visión-general)
2. [Patrón Arquitectónico](#-patrón-arquitectónico)
3. [Componentes del Sistema](#-componentes-del-sistema)
4. [Flujo de Datos](#-flujo-de-datos)
5. [Decisiones Arquitectónicas](#-decisiones-arquitectónicas)
6. [Patrones de Diseño](#-patrones-de-diseño)
7. [Persistencia de Datos](#-persistencia-de-datos)
8. [Seguridad](#-seguridad)
9. [Escalabilidad y Resiliencia](#-escalabilidad-y-resiliencia)
10. [Integración y Comunicación](#-integración-y-comunicación)
11. [Infraestructura](#-infraestructura)

---

## 🎯 Visión General

**FlightOnTime** es un sistema empresarial de predicción de puntualidad de vuelos que implementa una **arquitectura de microservicios híbrida** con las siguientes características:

- **Desacoplamiento de servicios** por responsabilidad y tecnología
- **Orquestador central** para lógica de negocio empresarial
- **Servicio especializado de ML** para predicciones
- **Frontend desacoplado** con diseño moderno
- **Base de datos PostgreSQL** para persistencia
- **Comunicación síncrona** vía HTTP/REST
- **Contrato de integración formal** en JSON

### Objetivos Arquitectónicos

✅ **Separación de Responsabilidades**: Cada servicio tiene un propósito único y bien definido  
✅ **Escalabilidad Independiente**: Los servicios pueden escalar de forma autónoma  
✅ **Tecnologías Especializadas**: Java para orquestación, Python para ML  
✅ **Mantenibilidad**: Código modular, documentado y siguiendo principios SOLID  
✅ **Resiliencia**: Fallbacks, health checks y manejo robusto de errores  
✅ **Observabilidad**: Logging estructurado y monitoreo de salud  
✅ **Persistencia**: Historial completo de predicciones en PostgreSQL

---

## 🏗️ Patrón Arquitectónico

### Arquitectura de Microservicios con Orquestador

```mermaid
graph TB
    User[Usuario Final]
    Frontend[Frontend Nginx<br/>HTML/CSS/JS]
    Backend[Backend Spring Boot<br/>Orquestador]
    MLService[ML Service FastAPI<br/>Predicción ML]
    DB[(PostgreSQL<br/>Historial)]
    WeatherAPI[OpenWeatherMap API<br/>Clima]
    
    User -->|HTTP| Frontend
    Frontend -->|REST API| Backend
    Backend -->|HTTP| MLService
    Backend -->|JDBC| DB
    MLService -->|HTTP| WeatherAPI
```

### Diagrama de Arquitectura Completo

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USUARIO FINAL                               │
│                    (Navegador Web / Cliente)                        │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ HTTP/HTTPS
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    CAPA DE PRESENTACIÓN                             │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────┐    │
│  │  FRONTEND (Nginx + HTML/CSS/JavaScript)                   │    │
│  │  • Interfaz de usuario Oracle Redwood                     │    │
│  │  • Predicción Individual                                   │    │
│  │  • Predicción por Lote (Batch)                             │    │
│  │  • Historial de Predicciones                               │    │
│  │  • Estadísticas y Gráficas                                 │    │
│  │  • Puerto: 80 (8081 en Docker)                             │    │
│  └───────────────────────────────────────────────────────────┘    │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ HTTP REST API
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    CAPA DE ORQUESTACIÓN                             │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────┐    │
│  │  BACKEND (Java 17 + Spring Boot 3.2.1)                    │    │
│  │  • Orquestador empresarial                                 │    │
│  │  • Validación de negocio                                   │    │
│  │  • Persistencia PostgreSQL                                 │    │
│  │  • Batch Processing                                        │    │
│  │  • Estadísticas Agregadas                                  │    │
│  │  • Puerto: 8080                                            │    │
│  └───────────────────────────────────────────────────────────┘    │
└──────────────┬──────────────────────────────┬─────────────────────┘
               │                              │
               │ HTTP                         │ JDBC
               ▼                              ▼
┌──────────────────────────┐    ┌────────────────────────────────┐
│   CAPA DE PREDICCIÓN     │    │   CAPA DE PERSISTENCIA        │
│                          │    │                                │
│  ┌────────────────────┐  │    │  ┌──────────────────────────┐ │
│  │  ML SERVICE        │  │    │  │  PostgreSQL 15            │ │
│  │  (FastAPI)         │  │    │  │  • prediction_history    │ │
│  │  • model.joblib     │  │    │  • Índices optimizados     │ │
│  │  • Haversine        │  │    │  • Puerto: 5432            │ │
│  │  • 397+ aeropuertos │  │    │  └──────────────────────────┘ │
│  │  • Puerto: 8001    │  │    │                                │
│  └────────────────────┘  │    └────────────────────────────────┘
│                          │
│  ┌────────────────────┐  │
│  │  OpenWeatherMap    │  │
│  │  API               │  │
│  │  • Clima real-time │  │
│  └────────────────────┘  │
└──────────────────────────┘
```

### Características del Patrón

| Característica | Descripción |
|----------------|-------------|
| **Tipo** | Microservicios con Orquestador Central |
| **Comunicación** | Síncrona (HTTP/REST) |
| **Acoplamiento** | Bajo (servicios independientes) |
| **Cohesión** | Alta (responsabilidades bien definidas) |
| **Escalabilidad** | Horizontal (por servicio) |
| **Despliegue** | Independiente (Docker containers) |
| **Persistencia** | PostgreSQL (relacional) |

---

## 🔧 Componentes del Sistema

### 1️⃣ Frontend (Capa de Presentación)

**Responsabilidad**: Interfaz de usuario y experiencia del cliente

```
frontend/
├── index.html          # Dashboard principal
├── batch.html          # Predicción por lote
├── history.html         # Historial de predicciones
├── stats.html          # Estadísticas
├── about.html          # Acerca de
├── styles.css          # Estilos centralizados (Oracle Redwood)
├── app.js              # Lógica de aplicación
├── i18n.js             # Internacionalización
├── airline_data.js     # Datos de aerolíneas
├── nginx.conf          # Configuración del servidor
└── Dockerfile          # Imagen Docker
```

**Tecnologías**:
- HTML5 (estructura semántica)
- CSS3 (Flexbox, Grid, Variables CSS, Animaciones)
- JavaScript ES6+ (Fetch API, Async/Await)
- Chart.js (gráficas interactivas)
- SheetJS (exportación a Excel)
- Nginx (servidor web)

**Características**:
- ✅ Diseño responsive (mobile-first)
- ✅ Validación de formularios en cliente
- ✅ Loading states y manejo de errores
- ✅ Animaciones y micro-interacciones
- ✅ Paleta de colores Oracle Redwood
- ✅ Internacionalización (Español/Inglés)
- ✅ Conversión de unidades (SI/Imperial)

**Endpoints Consumidos**:
- `POST /api/predict` - Predicción individual
- `POST /api/batch-predict` - Procesamiento por lote
- `GET /api/predictions` - Historial con filtros
- `GET /api/stats` - Estadísticas agregadas

---

### 2️⃣ Backend (Capa de Orquestación)

**Responsabilidad**: Orquestador empresarial, validación de negocio y persistencia

```
backend/
├── src/main/java/com/oracle/flightontime/
│   ├── FlightOnTimeApplication.java
│   ├── controller/
│   │   └── PredictionController.java     # Endpoints REST
│   ├── service/
│   │   ├── PredictionService.java        # Lógica de predicción
│   │   ├── BatchPredictionService.java   # Procesamiento batch
│   │   ├── PredictionHistoryService.java # Gestión de historial
│   │   └── StatsService.java            # Estadísticas
│   ├── entity/
│   │   └── PredictionHistory.java       # Entidad JPA
│   ├── repository/
│   │   └── PredictionHistoryRepository.java # Repositorio Spring Data
│   ├── dto/
│   │   ├── PredictionRequestDTO.java
│   │   ├── PredictionResponseDTO.java
│   │   └── WeatherDataDTO.java
│   ├── config/
│   │   ├── AirlineConfig.java           # Configuración aerolíneas
│   │   └── WebClientConfig.java         # Cliente HTTP reactivo
│   └── util/
│       └── GeoUtils.java                # Utilidades geográficas
├── src/main/resources/
│   ├── application.properties
│   ├── schema.sql                       # Script de BD
│   └── aerolinea_origin_dest.json
├── pom.xml
└── Dockerfile
```

**Tecnologías**:
- Java 17 (LTS)
- Spring Boot 3.2.1
- Spring Data JPA
- PostgreSQL Driver
- Spring WebFlux (cliente HTTP reactivo)
- Lombok (reducción de boilerplate)
- Bean Validation (validación de DTOs)
- Maven (gestión de dependencias)

**Responsabilidades Principales**:

1. **Validación de Entrada**:
   ```java
   @NotBlank(message = "La aerolínea es obligatoria")
   private String aerolinea;
   
   @Pattern(regexp = "^[A-Z]{3}$", message = "Código IATA inválido")
   private String origen;
   ```

2. **Orquestación de Servicios**:
   - Llamada al ML Service
   - Enriquecimiento de respuesta
   - Manejo de timeouts (10s)

3. **Persistencia**:
   - Guardado de todas las predicciones
   - Consultas con paginación
   - Filtros avanzados

4. **Procesamiento Batch**:
   - Lectura de archivos CSV
   - Procesamiento asíncrono
   - Generación de batch_id único

5. **Estadísticas**:
   - Agregaciones por aerolínea
   - Agregaciones por aeropuerto
   - Cálculo de porcentajes

**Endpoints Expuestos**:

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/predict` | Predicción individual |
| POST | `/api/batch-predict` | Procesamiento por lote |
| GET | `/api/predictions` | Historial con filtros y paginación |
| GET | `/api/predictions/filters` | Opciones de filtros |
| GET | `/api/stats` | Estadísticas agregadas |
| GET | `/api/health` | Health check |
| GET | `/api/docs` | Documentación automática |

**Configuración** (`application.properties`):
```properties
server.port=8080
ml.service.url=http://ml-service:8001
ml.service.timeout=10
spring.datasource.url=jdbc:postgresql://postgres:5432/flightontime
spring.datasource.username=flightontime
spring.datasource.password=flightontime123
```

---

### 3️⃣ ML Service (Capa de Predicción)

**Responsabilidad**: Motor de predicción con Machine Learning

```
ml-service/
├── main.py                # Aplicación FastAPI
├── airport_coords.py      # Diccionario de aeropuertos (397+)
├── random_forest_v3.joblib # Modelo ML entrenado
├── model_v3_info.json    # Información del modelo
├── requirements.txt       # Dependencias Python
└── Dockerfile             # Imagen Docker
```

**Tecnologías**:
- Python 3.11
- FastAPI (framework web moderno)
- scikit-learn (modelo ML)
- pandas/numpy (manipulación de datos)
- requests (cliente HTTP)
- joblib (serialización del modelo)
- uvicorn (servidor ASGI)

**Componentes Internos**:

1. **Modelo ML** (`random_forest_v3.joblib`):
   - Tipo: RandomForestClassifier
   - Árboles: 98
   - Features: 15
   - Tamaño: ~547 MB
   - Tiempo de carga: ~40 segundos
   - Tiempo de inferencia: ~32ms

2. **Diccionario de Aeropuertos**:
   - 397+ aeropuertos internacionales
   - Coordenadas lat/lon
   - Nombres y ciudades

3. **Cálculo de Distancia** (Fórmula de Haversine):
   ```python
   def calcular_distancia_haversine(lat1, lon1, lat2, lon2):
       R = 6371  # Radio de la Tierra en km
       # ... cálculo geodésico
       return distancia_km
   ```

4. **Integración Meteorológica**:
   - Consulta a OpenWeatherMap API
   - Clima para origen y destino
   - Fallback automático si falla

**Endpoints Expuestos**:

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/predict_internal` | Predicción interna (llamado por backend) |
| GET | `/airports` | Lista de aeropuertos disponibles |
| GET | `/health` | Health check del servicio |

**Flujo de Predicción**:

```python
1. Recibir solicitud → PredictionRequest
2. Validar códigos IATA → airport_coords.py
3. Calcular distancia → Haversine
4. Obtener clima → OpenWeatherMap API (origen y destino)
5. Preparar features → DataFrame (15 características)
6. Aplicar encoders → LabelEncoder
7. Ejecutar predicción → model.predict()
8. Calcular probabilidad → model.predict_proba()
9. Construir respuesta → PredictionResponse
```

---

### 4️⃣ Base de Datos PostgreSQL

**Responsabilidad**: Persistencia de historial de predicciones

**Esquema Principal**:

```sql
CREATE TABLE prediction_history (
    id BIGSERIAL PRIMARY KEY,
    aerolinea VARCHAR(50) NOT NULL,
    origen VARCHAR(3) NOT NULL,
    destino VARCHAR(3) NOT NULL,
    fecha_partida VARCHAR(50),
    distancia_km DOUBLE PRECISION,
    prediccion INTEGER NOT NULL,
    probabilidad DOUBLE PRECISION NOT NULL,
    confianza DOUBLE PRECISION,
    fecha_prediccion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    batch_id VARCHAR(100)
);
```

**Índices**:
- `idx_prediction_history_fecha_prediccion`
- `idx_prediction_history_aerolinea`
- `idx_prediction_history_origen`
- `idx_prediction_history_destino`
- `idx_prediction_history_prediccion`
- `idx_prediction_history_batch_id`

**Características**:
- ✅ Persistencia automática de todas las predicciones
- ✅ Búsqueda por batch_id para agrupar resultados
- ✅ Paginación eficiente con Spring Data JPA
- ✅ Filtros avanzados con Query Methods

---

## 🔄 Flujo de Datos

### Flujo Completo de Predicción Individual

```
┌──────────────────────────────────────────────────────────────────┐
│ PASO 1: Usuario ingresa datos en el formulario                  │
│ ┌──────────────────────────────────────────────────────────┐    │
│ │ Aerolínea: DL (Delta)                                  │    │
│ │ Origen: ATL (Atlanta)                                   │    │
│ │ Destino: JFK (New York)                                │    │
│ │ Fecha: 2026-01-15T14:30:00                             │    │
│ └──────────────────────────────────────────────────────────┘    │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 2: Frontend envía solicitud HTTP POST                      │
│ POST http://localhost:8080/api/predict                           │
│ Content-Type: application/json                                   │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 3: Backend valida la solicitud                             │
│ ✓ Validación Bean Validation                                    │
│ ✓ Validación de negocio (AirlineConfig)                         │
│ ✓ Normalización a mayúsculas                                    │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 4: Backend reenvía al ML Service                           │
│ POST http://ml-service:8001/predict_internal                   │
│ Timeout: 10 segundos                                             │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 5: ML Service procesa la solicitud                         │
│                                                                  │
│ 5.1 Buscar coordenadas:                                         │
│     ATL → lat: 33.6407, lon: -84.4277                           │
│     JFK → lat: 40.6413, lon: -73.7781                           │
│                                                                  │
│ 5.2 Calcular distancia (Haversine):                             │
│     distancia_km = 1208.45 km                                    │
│                                                                  │
│ 5.3 Consultar clima (OpenWeatherMap):                           │
│     Origen: temperatura, humedad, viento, etc.                  │
│     Destino: temperatura, humedad, viento, etc.                  │
│                                                                  │
│ 5.4 Preparar features (15 características):                    │
│     - Codificación cíclica (mes, día semana)                    │
│     - Características temporales                                │
│     - Encoders (aerolínea, origen, destino)                     │
│                                                                  │
│ 5.5 Ejecutar predicción (model.joblib):                         │
│     prediccion = 0 (Puntual)                                     │
│     probabilidad_retraso = 0.15 (15%)                           │
│     confianza = 0.85 (85%)                                      │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 6: ML Service retorna respuesta al Backend                 │
│ PredictionResponseDTO (JSON)                                     │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 7: Backend enriquece y persiste                            │
│ • Agregar nombres de aeropuertos                                │
│ • Agregar tiempo_respuesta_ms                                    │
│ • Guardar en PostgreSQL (prediction_history)                     │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 8: Backend retorna respuesta al Frontend                   │
│ PredictionResponseDTO completo                                   │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 9: Frontend renderiza el resultado                         │
│ • Tarjeta de predicción                                         │
│ • Métricas (probabilidad, confianza)                            │
│ • Datos de clima (origen y destino)                            │
│ • Metadata del vuelo                                            │
└──────────────────────────────────────────────────────────────────┘
```

### Flujo de Procesamiento por Lote (Batch)

```
┌──────────────────────────────────────────────────────────────────┐
│ PASO 1: Usuario sube archivo CSV                                │
│ batch.html → Drag & Drop o selección de archivo                 │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 2: Frontend envía archivo al Backend                       │
│ POST /api/batch-predict                                          │
│ Content-Type: multipart/form-data                                │
│ file: vuelos.csv                                                 │
│ batch_id: BATCH-ABC123 (opcional)                                │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 3: Backend valida y procesa CSV                            │
│ • Validar formato CSV                                           │
│ • Parsear líneas                                                │
│ • Validar columnas requeridas                                   │
│ • Generar batch_id si no se proporciona                         │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 4: Backend procesa cada vuelo                              │
│ Para cada fila del CSV:                                         │
│   1. Crear PredictionRequestDTO                                 │
│   2. Llamar a PredictionService.predict()                       │
│   3. Guardar en PostgreSQL con batch_id                         │
│   4. Acumular resultados                                        │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 5: Backend retorna resultados                              │
│ {                                                                │
│   "total_predicciones": 25,                                      │
│   "resultados": [ /* array de predicciones */ ]                 │
│ }                                                                │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 6: Frontend muestra resultados                              │
│ • Tabla con todas las predicciones                              │
│ • Botón de exportación a Excel                                   │
│ • ID de lote para referencia                                    │
└──────────────────────────────────────────────────────────────────┘
```

### Flujo de Consulta de Estadísticas

```
┌──────────────────────────────────────────────────────────────────┐
│ PASO 1: Usuario aplica filtros en stats.html                    │
│ • Fechas (inicio/fin)                                            │
│ • Aerolínea                                                      │
│ • Aeropuerto                                                     │
│ • Batch ID                                                       │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 2: Frontend consulta estadísticas                           │
│ GET /api/stats?inicio=2026-01-01&fin=2026-01-31                  │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 3: Backend consulta PostgreSQL                             │
│ • Agregaciones por aerolínea                                    │
│ • Agregaciones por aeropuerto                                   │
│ • Cálculo de porcentajes                                        │
│ • Conteos totales                                                │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 4: Backend retorna estadísticas                             │
│ {                                                                │
│   "total_predicciones": 150,                                     │
│   "total_puntuales": 120,                                        │
│   "total_retrasados": 30,                                        │
│   "porcentaje_puntuales": 80.0,                                  │
│   "porcentaje_retrasados": 20.0,                                 │
│   "estadisticas_por_aerolinea": [ /* ... */ ],                  │
│   "estadisticas_por_aeropuerto_origen": [ /* ... */ ]           │
│ }                                                                │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│ PASO 5: Frontend renderiza gráficas                             │
│ • Chart.js: Pie chart (Puntuales vs Retrasados)                │
│ • Chart.js: Bar chart (% Retrasados por Aerolínea)             │
│ • Chart.js: Bar chart (Top 10 Aeropuertos)                      │
│ • Chart.js: Bar chart (Salidas Atrasadas por Franja Horaria)    │
└──────────────────────────────────────────────────────────────────┘
```

---

## 🎨 Decisiones Arquitectónicas

### ADR 001: Arquitectura de Microservicios

**Contexto**: Necesidad de separar responsabilidades entre orquestación de negocio y predicción ML.

**Decisión**: Implementar arquitectura de microservicios con:
- Backend Java (orquestación y persistencia)
- ML Service Python (predicción)
- Frontend desacoplado
- PostgreSQL (persistencia)

**Consecuencias**:
- ✅ **Positivas**: Escalabilidad independiente, tecnologías especializadas, mantenibilidad
- ⚠️ **Negativas**: Mayor complejidad operacional, latencia de red

---

### ADR 002: Comunicación Síncrona HTTP/REST

**Contexto**: Necesidad de comunicación entre servicios.

**Decisión**: Usar HTTP/REST síncrono en lugar de mensajería asíncrona.

**Razones**:
- Simplicidad de implementación
- Menor latencia para casos de uso en tiempo real
- Facilidad de debugging y monitoreo
- No requiere infraestructura adicional (message broker)

**Consecuencias**:
- ✅ **Positivas**: Simplicidad, bajo acoplamiento temporal
- ⚠️ **Negativas**: Acoplamiento espacial, requiere disponibilidad simultánea

---

### ADR 003: Java para Backend, Python para ML

**Contexto**: Elección de tecnologías por capa.

**Decisión**:
- **Backend**: Java 17 + Spring Boot (orquestación empresarial)
- **ML Service**: Python 3.11 + FastAPI (predicción ML)

**Razones**:
- Java: Ecosistema empresarial robusto, Spring Boot maduro
- Python: Ecosistema ML líder (scikit-learn, pandas, numpy)
- Separación de responsabilidades por tecnología

**Consecuencias**:
- ✅ **Positivas**: Mejor herramienta para cada trabajo
- ⚠️ **Negativas**: Múltiples stacks tecnológicos

---

### ADR 004: PostgreSQL para Persistencia

**Contexto**: Necesidad de almacenar historial de predicciones.

**Decisión**: Usar PostgreSQL como base de datos relacional.

**Razones**:
- ACID compliance para integridad de datos
- Soporte para consultas complejas y agregaciones
- Índices para optimización de búsquedas
- Spring Data JPA para abstracción

**Consecuencias**:
- ✅ **Positivas**: Integridad de datos, consultas complejas, relaciones
- ⚠️ **Negativas**: Escalabilidad vertical limitada

---

### ADR 005: Procesamiento Batch Síncrono

**Contexto**: Necesidad de procesar múltiples vuelos en un archivo CSV.

**Decisión**: Procesamiento síncrono en el mismo request HTTP.

**Razones**:
- Simplicidad de implementación
- Feedback inmediato al usuario
- No requiere infraestructura adicional (queue)

**Consecuencias**:
- ✅ **Positivas**: Simplicidad, feedback inmediato
- ⚠️ **Negativas**: Timeout para archivos grandes, bloqueo del request

**Nota**: Para producción, considerar procesamiento asíncrono con colas.

---

## 🎯 Patrones de Diseño

### 1. Facade Pattern (Fachada)

**Ubicación**: Backend como fachada del ML Service

```java
@Service
public class PredictionService {
    
    public PredictionResponseDTO predict(PredictionRequestDTO request) {
        // Orquesta múltiples operaciones:
        // 1. Validación
        // 2. Llamada al ML Service
        // 3. Enriquecimiento de respuesta
        // 4. Persistencia
        // 5. Manejo de errores
    }
}
```

---

### 2. Repository Pattern

**Ubicación**: Backend (Spring Data JPA)

```java
@Repository
public interface PredictionHistoryRepository 
    extends JpaRepository<PredictionHistory, Long> {
    
    Page<PredictionHistory> findByFechaPrediccionBetween(
        LocalDateTime inicio, 
        LocalDateTime fin, 
        Pageable pageable
    );
    
    List<PredictionHistory> findByBatchId(String batchId);
}
```

---

### 3. Service Layer Pattern

**Ubicación**: Backend

```java
@RestController
public class PredictionController {
    private final PredictionService service;
    
    @PostMapping("/predict")
    public ResponseEntity<PredictionResponseDTO> predict(
        @RequestBody PredictionRequestDTO request) {
        return ResponseEntity.ok(service.predict(request));
    }
}

@Service
public class PredictionService {
    // Lógica de negocio aquí
}
```

---

### 4. DTO Pattern (Data Transfer Object)

**Ubicación**: Todos los servicios

```java
@Data
@Builder
public class PredictionRequestDTO {
    @NotBlank
    private String aerolinea;
    
    @Pattern(regexp = "^[A-Z]{3}$")
    private String origen;
    
    @Pattern(regexp = "^[A-Z]{3}$")
    private String destino;
    
    private String fechaPartida;
}
```

---

## 💾 Persistencia de Datos

### Esquema de Base de Datos

Ver documento completo: [DATABASE_SCHEMA.md](../DATABASE_SCHEMA.md)

**Tabla Principal**: `prediction_history`

**Campos Clave**:
- `id`: Identificador único (BIGSERIAL)
- `batch_id`: Agrupa predicciones de un mismo lote
- `fecha_prediccion`: Timestamp de cuando se realizó
- Índices optimizados para consultas frecuentes

### Estrategia de Persistencia

1. **Guardado Automático**: Todas las predicciones se guardan automáticamente
2. **Transaccionalidad**: Cada predicción es una transacción independiente
3. **Fallback**: Si falla el guardado, la predicción aún se retorna

---

## 🔐 Seguridad

### Seguridad Actual (Desarrollo)

#### ✅ Implementado

1. **Validación de Entrada**:
   ```java
   @Pattern(regexp = "^[A-Z]{3}$", message = "Código IATA inválido")
   private String origen;
   ```

2. **Sanitización de Datos**:
   - Regex para códigos IATA
   - Validación de formato de fechas
   - Validación de campos obligatorios

3. **CORS Habilitado**:
   ```java
   @CrossOrigin(origins = "*")
   ```

4. **Health Checks**:
   - Monitoreo de disponibilidad
   - Detección temprana de fallos

#### ⚠️ Limitaciones de Seguridad

- No hay autenticación
- No hay autorización
- CORS abierto a todos los orígenes
- API Key de OpenWeatherMap hardcodeada
- Sin rate limiting
- Sin HTTPS obligatorio

### Recomendaciones para Producción

Ver documento completo: [SECURITY.md](../SECURITY.md)

---

## 🚀 Escalabilidad y Resiliencia

### Escalabilidad Horizontal

#### Servicios Stateless

Todos los servicios son **stateless**, lo que permite escalado horizontal:

```yaml
# Escalar ML Service a 3 instancias
docker-compose up --scale ml-service=3
```

#### Load Balancing

```
┌─────────────┐
│   Backend   │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Load        │
│ Balancer    │
└──────┬──────┘
       │
       ├─────────────┬─────────────┬─────────────┐
       ▼             ▼             ▼             ▼
┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐
│ ML Service │ │ ML Service │ │ ML Service │ │ ML Service │
│ Instance 1 │ │ Instance 2 │ │ Instance 3 │ │ Instance 4 │
└────────────┘ └────────────┘ └────────────┘ └────────────┘
```

### Resiliencia

#### 1. Health Checks

Todos los servicios implementan health checks:

```yaml
healthcheck:
  test: ["CMD", "wget", "--spider", "http://localhost:8080/api/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 60s
```

#### 2. Timeouts

```java
WebClient webClient = WebClient.builder()
    .baseUrl(mlServiceUrl)
    .clientConnector(new ReactorClientHttpConnector(
        HttpClient.create()
            .responseTimeout(Duration.ofSeconds(10))
    ))
    .build();
```

#### 3. Fallback (Modo Mock)

```java
public PredictionResponseDTO predict(PredictionRequestDTO request) {
    try {
        return callMLService(request);
    } catch (Exception e) {
        logger.error("ML Service falló, usando modo mock", e);
        return getMockResponse(request);
    }
}
```

---

## 🔗 Integración y Comunicación

### Contrato de Integración JSON

Documentado en: [CONTRATO_INTEGRACION.md](../integration/CONTRATO_INTEGRACION.md)

### Códigos de Estado HTTP

| Código | Significado | Uso |
|--------|-------------|-----|
| 200 | OK | Operación exitosa |
| 400 | Bad Request | Validación fallida o datos inválidos |
| 404 | Not Found | Endpoint no existe |
| 500 | Internal Server Error | Error inesperado en el servidor |
| 503 | Service Unavailable | Servicio dependiente no disponible |

---

## 🐳 Infraestructura

### Docker Compose

Ver documento completo: [DOCKER_SETUP.md](../DOCKER_SETUP.md)

**Servicios**:
- `postgres`: Base de datos PostgreSQL
- `ml-service`: Servicio de Machine Learning
- `backend`: API Spring Boot
- `frontend`: Interfaz web Nginx

### Orden de Inicio

```
1. postgres (10s start period)
   └─ Health check: pg_isready
   
2. ml-service (40s start period)
   └─ Espera: postgres healthy
   └─ Health check: /health
   
3. backend (60s start period)
   └─ Espera: ml-service healthy, postgres healthy
   └─ Health check: /api/health
   
4. frontend (10s start period)
   └─ Espera: backend healthy
   └─ Health check: /
```

---

## 📊 Métricas de Calidad

### Principios SOLID

| Principio | Implementación |
|-----------|----------------|
| **S**ingle Responsibility | Cada servicio tiene una responsabilidad única |
| **O**pen/Closed | DTOs extensibles sin modificación |
| **L**iskov Substitution | Interfaces consistentes |
| **I**nterface Segregation | DTOs específicos por caso de uso |
| **D**ependency Inversion | Inyección de dependencias (Spring) |

### Características de Calidad

| Característica | Nivel | Evidencia |
|----------------|-------|-----------|
| **Mantenibilidad** | Alta | Código modular, documentado, SOLID |
| **Escalabilidad** | Alta | Servicios stateless, horizontal scaling |
| **Resiliencia** | Media | Health checks, timeouts, fallbacks |
| **Seguridad** | Baja | Sin autenticación (desarrollo) |
| **Observabilidad** | Media | Logging estructurado, health checks |
| **Testabilidad** | Alta | Inyección de dependencias, DTOs |
| **Persistencia** | Alta | PostgreSQL con índices optimizados |

---

## 🎓 Conclusiones

### Fortalezas de la Arquitectura

✅ **Separación de Responsabilidades**: Cada servicio tiene un propósito claro  
✅ **Tecnologías Especializadas**: Java para orquestación, Python para ML  
✅ **Escalabilidad**: Servicios stateless, escalado horizontal  
✅ **Mantenibilidad**: Código modular, documentado, principios SOLID  
✅ **Flexibilidad**: Contrato de integración formal  
✅ **Resiliencia**: Health checks, timeouts, fallbacks  
✅ **Persistencia**: Historial completo en PostgreSQL

### Áreas de Mejora

⚠️ **Seguridad**: Implementar autenticación, autorización, HTTPS  
⚠️ **Observabilidad**: Agregar métricas, tracing distribuido  
⚠️ **Circuit Breaker**: Implementar Resilience4j  
⚠️ **Caché**: Agregar Redis para respuestas frecuentes  
⚠️ **API Gateway**: Centralizar routing y autenticación  
⚠️ **Procesamiento Asíncrono**: Colas para batch processing

---

## 📚 Referencias

### Documentación del Proyecto

- [README.md](../../README.md) - Guía de inicio rápido
- [CONTRATO_INTEGRACION.md](../integration/CONTRATO_INTEGRACION.md) - Contrato de API
- [DATABASE_SCHEMA.md](../DATABASE_SCHEMA.md) - Esquema de base de datos
- [CONFIGURATION_GUIDE.md](../CONFIGURATION_GUIDE.md) - Guía de configuración
- [DOCKER_SETUP.md](../DOCKER_SETUP.md) - Configuración Docker
- [MONITORING.md](../MONITORING.md) - Monitoreo y observabilidad
- [SECURITY.md](../SECURITY.md) - Consideraciones de seguridad

### Tecnologías

- [Spring Boot Documentation](https://spring.io/projects/spring-boot)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [scikit-learn Documentation](https://scikit-learn.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

### Patrones y Principios

- [Microservices Patterns](https://microservices.io/patterns/)
- [SOLID Principles](https://en.wikipedia.org/wiki/SOLID)
- [12-Factor App](https://12factor.net/)
- [RESTful API Design](https://restfulapi.net/)

---

## 📞 Contacto

**Equipo de Arquitectura**: Oracle Enterprise Partner  
**Versión del Documento**: 1.0.0  
**Última Actualización**: 2026-01-16

---

**© 2026 FlightOnTime - Oracle Enterprise Partner**
