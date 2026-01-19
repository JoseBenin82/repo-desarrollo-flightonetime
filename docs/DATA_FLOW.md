# ============================================================================
# FLUJO DE DATOS - FLIGHTONTIME
# ============================================================================
# Documentación completa de flujos de datos del sistema
# Oracle Enterprise Partner | Sistema de Misión Crítica
# ============================================================================

![Versión](https://img.shields.io/badge/Versión-1.0.0-blue)

## 📋 Tabla de Contenidos

1. [Flujo de Predicción Individual](#-flujo-de-predicción-individual)
2. [Flujo de Procesamiento por Lote](#-flujo-de-procesamiento-por-lote)
3. [Flujo de Consulta de Estadísticas](#-flujo-de-consulta-de-estadísticas)
4. [Flujo de Persistencia](#-flujo-de-persistencia)
5. [Transformación de Datos](#-transformación-de-datos)

---

## 🔄 Flujo de Predicción Individual

Ver diagrama completo en: [ARCHITECTURE.md](architecture/ARCHITECTURE.md)

### Pasos Detallados

1. **Usuario → Frontend**: Ingreso de datos del vuelo
2. **Frontend → Backend**: POST /api/predict con JSON
3. **Backend**: Validación de entrada
4. **Backend → ML Service**: POST /predict_internal
5. **ML Service**: 
   - Cálculo de distancia (Haversine)
   - Consulta de clima (OpenWeatherMap)
   - Preparación de features (15 características)
   - Predicción con modelo ML
6. **ML Service → Backend**: PredictionResponseDTO
7. **Backend**: 
   - Enriquecimiento de metadata
   - Persistencia en PostgreSQL
8. **Backend → Frontend**: Respuesta completa
9. **Frontend**: Renderizado de resultados

---

## 📦 Flujo de Procesamiento por Lote

1. **Usuario**: Sube archivo CSV
2. **Frontend**: Envía multipart/form-data
3. **Backend**: 
   - Valida formato CSV
   - Parsea líneas
   - Genera batch_id único
4. **Backend**: Para cada fila:
   - Crea PredictionRequestDTO
   - Llama a PredictionService
   - Guarda con batch_id
5. **Backend → Frontend**: Array de resultados
6. **Frontend**: Muestra tabla y opción de exportar

---

## 📊 Flujo de Consulta de Estadísticas

1. **Usuario**: Aplica filtros en stats.html
2. **Frontend**: GET /api/stats con query parameters
3. **Backend**: 
   - Construye consultas SQL agregadas
   - Consulta PostgreSQL
   - Calcula porcentajes
4. **Backend → Frontend**: Estadísticas agregadas
5. **Frontend**: Renderiza gráficas con Chart.js

---

## 💾 Flujo de Persistencia

1. **Predicción completada**: Backend recibe respuesta del ML Service
2. **Crear entidad**: PredictionHistory entity
3. **Guardar**: Spring Data JPA → PostgreSQL
4. **Confirmación**: Transacción commit
5. **Índices**: Actualización automática de índices

---

## 🔄 Transformación de Datos

### Request → Features del Modelo

Ver: [CONTRATO_INTEGRACION.md](integration/CONTRATO_INTEGRACION.md) - Sección 4

---

**© 2026 FlightOnTime - Oracle Enterprise Partner**
