# ============================================================================
# ESQUEMA DE BASE DE DATOS - FLIGHTONTIME
# ============================================================================
# Documentación completa del esquema de base de datos PostgreSQL
# Oracle Enterprise Partner | Sistema de Misión Crítica
# ============================================================================

![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![Versión](https://img.shields.io/badge/Versión-1.0.0-blue)

## 📋 Tabla de Contenidos

1. [Visión General](#-visión-general)
2. [Esquema de Tablas](#-esquema-de-tablas)
3. [Índices](#-índices)
4. [Relaciones](#-relaciones)
5. [Scripts de Migración](#-scripts-de-migración)
6. [Optimización y Performance](#-optimización-y-performance)

---

## 🎯 Visión General

FlightOnTime utiliza **PostgreSQL 15** como base de datos relacional para almacenar el historial completo de todas las predicciones realizadas por el sistema.

### Características Principales

- ✅ **ACID Compliance**: Integridad transaccional garantizada
- ✅ **Índices Optimizados**: Búsquedas rápidas por múltiples criterios
- ✅ **Escalabilidad**: Soporte para millones de registros
- ✅ **Spring Data JPA**: Abstracción de acceso a datos
- ✅ **Paginación Eficiente**: Consultas optimizadas con Pageable

---

## 📊 Esquema de Tablas

### Tabla: `prediction_history`

**Descripción**: Almacena el historial completo de todas las predicciones realizadas por el sistema, incluyendo predicciones individuales y procesadas por lotes.

#### Estructura de la Tabla

```sql
CREATE TABLE IF NOT EXISTS prediction_history (
    id BIGSERIAL PRIMARY KEY,
    aerolinea VARCHAR(50) NOT NULL,
    origen VARCHAR(3) NOT NULL,
    destino VARCHAR(3) NOT NULL,
    fecha_partida VARCHAR(50),
    distancia_km DOUBLE PRECISION,
    prediccion INTEGER NOT NULL,
    prevision VARCHAR(50),
    probabilidad DOUBLE PRECISION NOT NULL,
    confianza DOUBLE PRECISION,
    fecha_prediccion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    batch_id VARCHAR(100)
);
```

#### Descripción de Columnas

| Columna | Tipo | Nullable | Default | Descripción |
|---------|------|----------|---------|-------------|
| `id` | BIGSERIAL | NO | AUTO_INCREMENT | Identificador único autoincremental |
| `aerolinea` | VARCHAR(50) | NO | - | Código IATA de aerolínea (ej: "DL", "WN") |
| `origen` | VARCHAR(3) | NO | - | Código IATA del aeropuerto de origen (3 letras) |
| `destino` | VARCHAR(3) | NO | - | Código IATA del aeropuerto de destino (3 letras) |
| `fecha_partida` | VARCHAR(50) | YES | NULL | Fecha y hora de partida del vuelo (ISO-8601) |
| `distancia_km` | DOUBLE PRECISION | YES | NULL | Distancia del vuelo en kilómetros (calculada con Haversine) |
| `prediccion` | INTEGER | NO | - | Predicción: 0 = Puntual, 1 = Retrasado |
| `prevision` | VARCHAR(50) | YES | NULL | Texto descriptivo de la predicción (legacy, puede estar vacío) |
| `probabilidad` | DOUBLE PRECISION | NO | - | Probabilidad de retraso (0.0 a 1.0) |
| `confianza` | DOUBLE PRECISION | YES | NULL | Nivel de confianza de la predicción (0.0 a 1.0) |
| `fecha_prediccion` | TIMESTAMP | NO | CURRENT_TIMESTAMP | Timestamp de cuando se realizó la predicción |
| `batch_id` | VARCHAR(100) | YES | NULL | ID único del lote (batch) para agrupar predicciones procesadas juntas |

#### Comentarios en la Tabla

```sql
COMMENT ON TABLE prediction_history IS 'Historial de todas las predicciones realizadas por el sistema';
COMMENT ON COLUMN prediction_history.id IS 'ID único autoincremental';
COMMENT ON COLUMN prediction_history.aerolinea IS 'Código IATA de aerolínea (2 letras)';
COMMENT ON COLUMN prediction_history.origen IS 'Código IATA del aeropuerto de origen (3 letras mayúsculas)';
COMMENT ON COLUMN prediction_history.destino IS 'Código IATA del aeropuerto de destino (3 letras mayúsculas)';
COMMENT ON COLUMN prediction_history.fecha_partida IS 'Fecha y hora de partida del vuelo en formato ISO-8601';
COMMENT ON COLUMN prediction_history.distancia_km IS 'Distancia del vuelo en kilómetros calculada con fórmula de Haversine';
COMMENT ON COLUMN prediction_history.prediccion IS 'Predicción binaria: 0 = Puntual, 1 = Retrasado';
COMMENT ON COLUMN prediction_history.prevision IS 'Texto descriptivo de la predicción (campo legacy, puede estar vacío)';
COMMENT ON COLUMN prediction_history.probabilidad IS 'Probabilidad de retraso como valor decimal entre 0.0 y 1.0';
COMMENT ON COLUMN prediction_history.confianza IS 'Nivel de confianza de la predicción como valor decimal entre 0.0 y 1.0';
COMMENT ON COLUMN prediction_history.fecha_prediccion IS 'Timestamp de cuando se realizó la predicción (automático)';
COMMENT ON COLUMN prediction_history.batch_id IS 'ID único del lote (batch) para agrupar predicciones procesadas juntas (formato: BATCH-XXXXXX)';
```

#### Ejemplo de Datos

```sql
INSERT INTO prediction_history (
    aerolinea, origen, destino, fecha_partida, distancia_km,
    prediccion, probabilidad, confianza, batch_id
) VALUES (
    'DL', 'ATL', 'JFK', '2026-01-15T14:30:00', 1208.45,
    0, 0.1523, 0.8477, 'BATCH-ABC123'
);
```

---

## 🔍 Índices

### Índices Creados

La base de datos incluye los siguientes índices para optimizar las consultas más frecuentes:

#### 1. Índice en `fecha_prediccion`

```sql
CREATE INDEX IF NOT EXISTS idx_prediction_history_fecha_prediccion 
    ON prediction_history(fecha_prediccion);
```

**Propósito**: Optimizar consultas por rango de fechas (muy común en historial y estadísticas)

**Uso**:
- Consultas con filtros de fecha (`fechaInicio`, `fechaFin`)
- Ordenamiento por fecha de predicción
- Estadísticas por período

#### 2. Índice en `aerolinea`

```sql
CREATE INDEX IF NOT EXISTS idx_prediction_history_aerolinea 
    ON prediction_history(aerolinea);
```

**Propósito**: Optimizar consultas filtradas por aerolínea

**Uso**:
- Filtros por aerolínea en historial
- Estadísticas por aerolínea
- Agregaciones por aerolínea

#### 3. Índice en `origen`

```sql
CREATE INDEX IF NOT EXISTS idx_prediction_history_origen 
    ON prediction_history(origen);
```

**Propósito**: Optimizar consultas filtradas por aeropuerto de origen

**Uso**:
- Filtros por aeropuerto de origen
- Estadísticas por aeropuerto
- Búsquedas de rutas específicas

#### 4. Índice en `destino`

```sql
CREATE INDEX IF NOT EXISTS idx_prediction_history_destino 
    ON prediction_history(destino);
```

**Propósito**: Optimizar consultas filtradas por aeropuerto de destino

**Uso**:
- Filtros por aeropuerto de destino
- Estadísticas por aeropuerto
- Búsquedas de rutas específicas

#### 5. Índice en `prediccion`

```sql
CREATE INDEX IF NOT EXISTS idx_prediction_history_prediccion 
    ON prediction_history(prediccion);
```

**Propósito**: Optimizar consultas filtradas por tipo de predicción (Puntual/Retrasado)

**Uso**:
- Filtros por tipo de predicción
- Estadísticas de puntuales vs retrasados
- Agregaciones por resultado

#### 6. Índice en `batch_id`

```sql
CREATE INDEX IF NOT EXISTS idx_prediction_history_batch_id 
    ON prediction_history(batch_id);
```

**Propósito**: Optimizar consultas de predicciones agrupadas por lote

**Uso**:
- Búsqueda de todas las predicciones de un lote específico
- Estadísticas por lote
- Exportación de resultados de batch

### Índices Compuestos (Recomendados para Producción)

Para consultas más complejas, se recomiendan los siguientes índices compuestos:

```sql
-- Índice compuesto para consultas por fecha y aerolínea
CREATE INDEX IF NOT EXISTS idx_prediction_history_fecha_aerolinea 
    ON prediction_history(fecha_prediccion, aerolinea);

-- Índice compuesto para consultas por batch_id y fecha
CREATE INDEX IF NOT EXISTS idx_prediction_history_batch_fecha 
    ON prediction_history(batch_id, fecha_prediccion);

-- Índice compuesto para consultas por origen y destino
CREATE INDEX IF NOT EXISTS idx_prediction_history_ruta 
    ON prediction_history(origen, destino);
```

---

## 🔗 Relaciones

### Modelo de Datos Actual

Actualmente, la base de datos utiliza un modelo **denormalizado** con una sola tabla principal. Esto es adecuado para el alcance actual del proyecto.

### Diagrama ER Simplificado

```
┌─────────────────────────────────────┐
│      prediction_history              │
├─────────────────────────────────────┤
│ PK  id (BIGSERIAL)                   │
│     aerolinea (VARCHAR)              │
│     origen (VARCHAR)                 │
│     destino (VARCHAR)                 │
│     fecha_partida (VARCHAR)          │
│     distancia_km (DOUBLE)             │
│     prediccion (INTEGER)             │
│     probabilidad (DOUBLE)             │
│     confianza (DOUBLE)               │
│     fecha_prediccion (TIMESTAMP)     │
│     batch_id (VARCHAR)               │
└─────────────────────────────────────┘
```

### Consideraciones de Normalización

**Modelo Actual (Denormalizado)**:
- ✅ Simplicidad de consultas
- ✅ Mejor performance para lecturas
- ⚠️ Redundancia de datos (nombres de aeropuertos repetidos)

**Modelo Normalizado (Futuro)**:
```sql
-- Tabla de aerolíneas
CREATE TABLE airlines (
    code VARCHAR(2) PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

-- Tabla de aeropuertos
CREATE TABLE airports (
    code VARCHAR(3) PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    city VARCHAR(100),
    country VARCHAR(100),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION
);

-- Tabla de predicciones (con foreign keys)
CREATE TABLE prediction_history (
    id BIGSERIAL PRIMARY KEY,
    airline_code VARCHAR(2) REFERENCES airlines(code),
    origin_code VARCHAR(3) REFERENCES airports(code),
    destination_code VARCHAR(3) REFERENCES airports(code),
    -- ... resto de campos
);
```

**Recomendación**: Mantener modelo denormalizado actual para simplicidad. Considerar normalización solo si:
- Se necesita mantener catálogos de aerolíneas/aeropuertos actualizados
- Se requiere integridad referencial estricta
- El volumen de datos justifica la complejidad adicional

---

## 📝 Scripts de Migración

### Script Inicial (schema.sql)

El script `backend/src/main/resources/schema.sql` se ejecuta automáticamente al inicializar el contenedor PostgreSQL.

**Ubicación**: `backend/src/main/resources/schema.sql`

**Contenido**:
```sql
-- Crear tabla
CREATE TABLE IF NOT EXISTS prediction_history (
    -- ... estructura completa
);

-- Crear índices
CREATE INDEX IF NOT EXISTS idx_prediction_history_fecha_prediccion 
    ON prediction_history(fecha_prediccion);
-- ... resto de índices

-- Comentarios
COMMENT ON TABLE prediction_history IS '...';
-- ... resto de comentarios
```

### Migraciones Futuras

Para cambios futuros en el esquema, se recomienda usar herramientas de migración:

#### Opción 1: Flyway

```xml
<!-- pom.xml -->
<dependency>
    <groupId>org.flywaydb</groupId>
    <artifactId>flyway-core</artifactId>
</dependency>
```

```sql
-- V1__Create_prediction_history.sql
-- V2__Add_batch_id_index.sql
-- V3__Add_composite_indexes.sql
```

#### Opción 2: Liquibase

```xml
<!-- pom.xml -->
<dependency>
    <groupId>org.liquibase</groupId>
    <artifactId>liquibase-core</artifactId>
</dependency>
```

---

## ⚡ Optimización y Performance

### Estrategias de Optimización

#### 1. Paginación

Todas las consultas de historial utilizan paginación para evitar cargar grandes volúmenes de datos:

```java
Page<PredictionHistory> findByFechaPrediccionBetween(
    LocalDateTime inicio,
    LocalDateTime fin,
    Pageable pageable
);
```

**Tamaño de página recomendado**: 20-50 registros

#### 2. Consultas con Filtros

Los filtros se aplican a nivel de base de datos para reducir el conjunto de resultados:

```java
@Query("SELECT p FROM PredictionHistory p WHERE " +
       "(:fechaInicio IS NULL OR p.fechaPrediccion >= :fechaInicio) AND " +
       "(:fechaFin IS NULL OR p.fechaPrediccion <= :fechaFin) AND " +
       "(:aerolinea IS NULL OR p.aerolinea = :aerolinea) AND " +
       "(:origen IS NULL OR p.origen = :origen) AND " +
       "(:destino IS NULL OR p.destino = :destino) AND " +
       "(:prediccion IS NULL OR p.prediccion = :prediccion) AND " +
       "(:batchId IS NULL OR p.batchId = :batchId)")
Page<PredictionHistory> findWithFilters(
    @Param("fechaInicio") LocalDateTime fechaInicio,
    @Param("fechaFin") LocalDateTime fechaFin,
    @Param("aerolinea") String aerolinea,
    @Param("origen") String origen,
    @Param("destino") String destino,
    @Param("prediccion") Integer prediccion,
    @Param("batchId") String batchId,
    Pageable pageable
);
```

#### 3. Agregaciones Optimizadas

Las estadísticas utilizan agregaciones SQL nativas para mejor performance:

```java
@Query("SELECT " +
       "COUNT(*) as total, " +
       "SUM(CASE WHEN p.prediccion = 1 THEN 1 ELSE 0 END) as retrasados, " +
       "SUM(CASE WHEN p.prediccion = 0 THEN 1 ELSE 0 END) as puntuales " +
       "FROM PredictionHistory p " +
       "WHERE p.fechaPrediccion BETWEEN :inicio AND :fin")
Map<String, Object> getStatsByDateRange(
    @Param("inicio") LocalDateTime inicio,
    @Param("fin") LocalDateTime fin
);
```

### Métricas de Performance

| Operación | Tiempo Esperado | Con Índices |
|-----------|----------------|-------------|
| INSERT (predicción individual) | < 10ms | N/A |
| SELECT con filtros simples | 50-200ms | 10-50ms |
| SELECT con filtros múltiples | 200-1000ms | 50-200ms |
| Agregaciones (stats) | 500-2000ms | 200-500ms |
| SELECT por batch_id | 50-200ms | 10-50ms |

### Recomendaciones para Grandes Volúmenes

#### Particionamiento (Partitioning)

Para tablas con millones de registros, considerar particionamiento por fecha:

```sql
-- Particionamiento por mes
CREATE TABLE prediction_history (
    -- ... campos
) PARTITION BY RANGE (fecha_prediccion);

CREATE TABLE prediction_history_2026_01 
    PARTITION OF prediction_history
    FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
```

#### Archivo de Datos Antiguos

Implementar estrategia de archivado:

```sql
-- Mover predicciones antiguas (> 1 año) a tabla de archivo
CREATE TABLE prediction_history_archive (
    LIKE prediction_history INCLUDING ALL
);

INSERT INTO prediction_history_archive
SELECT * FROM prediction_history
WHERE fecha_prediccion < NOW() - INTERVAL '1 year';

DELETE FROM prediction_history
WHERE fecha_prediccion < NOW() - INTERVAL '1 year';
```

---

## 🔧 Configuración de PostgreSQL

### Variables de Entorno (Docker)

```yaml
environment:
  - POSTGRES_DB=flightontime
  - POSTGRES_USER=flightontime
  - POSTGRES_PASSWORD=flightontime123
```

### Configuración de Conexión (Spring Boot)

```properties
spring.datasource.url=jdbc:postgresql://postgres:5432/flightontime
spring.datasource.username=flightontime
spring.datasource.password=flightontime123
spring.datasource.driver-class-name=org.postgresql.Driver

# Configuración de JPA/Hibernate
spring.jpa.hibernate.ddl-auto=validate
spring.jpa.show-sql=false
spring.jpa.properties.hibernate.dialect=org.hibernate.dialect.PostgreSQLDialect

# Configuración de conexión (HikariCP)
spring.datasource.hikari.maximum-pool-size=10
spring.datasource.hikari.minimum-idle=5
spring.datasource.hikari.connection-timeout=20000
```

### Configuración de Pool de Conexiones

**HikariCP** (pool de conexiones por defecto en Spring Boot):

```properties
# Tamaño del pool
spring.datasource.hikari.maximum-pool-size=10
spring.datasource.hikari.minimum-idle=5

# Timeouts
spring.datasource.hikari.connection-timeout=20000
spring.datasource.hikari.idle-timeout=300000
spring.datasource.hikari.max-lifetime=600000

# Validación
spring.datasource.hikari.connection-test-query=SELECT 1
```

---

## 📊 Consultas de Ejemplo

### Consulta Básica: Todas las Predicciones

```sql
SELECT * FROM prediction_history
ORDER BY fecha_prediccion DESC
LIMIT 20;
```

### Consulta con Filtros

```sql
SELECT * FROM prediction_history
WHERE fecha_prediccion >= '2026-01-01'
  AND fecha_prediccion <= '2026-01-31'
  AND aerolinea = 'DL'
  AND prediccion = 1
ORDER BY fecha_prediccion DESC
LIMIT 20;
```

### Consulta por Batch ID

```sql
SELECT * FROM prediction_history
WHERE batch_id = 'BATCH-ABC123'
ORDER BY fecha_prediccion DESC;
```

### Estadísticas Agregadas

```sql
SELECT 
    aerolinea,
    COUNT(*) as total,
    SUM(CASE WHEN prediccion = 1 THEN 1 ELSE 0 END) as retrasados,
    SUM(CASE WHEN prediccion = 0 THEN 1 ELSE 0 END) as puntuales,
    ROUND(
        100.0 * SUM(CASE WHEN prediccion = 1 THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) as porcentaje_retrasados
FROM prediction_history
WHERE fecha_prediccion >= '2026-01-01'
  AND fecha_prediccion <= '2026-01-31'
GROUP BY aerolinea
ORDER BY porcentaje_retrasados DESC;
```

### Top 10 Aeropuertos de Origen

```sql
SELECT 
    origen,
    COUNT(*) as total_predicciones,
    SUM(CASE WHEN prediccion = 1 THEN 1 ELSE 0 END) as retrasados
FROM prediction_history
WHERE fecha_prediccion >= '2026-01-01'
GROUP BY origen
ORDER BY total_predicciones DESC
LIMIT 10;
```

---

## 🔄 Backup y Recovery

### Estrategia de Backup

#### Backup Manual

```bash
# Backup completo de la base de datos
docker exec flightontime-postgres pg_dump -U flightontime flightontime > backup.sql

# Backup solo de la tabla prediction_history
docker exec flightontime-postgres pg_dump -U flightontime \
  -t prediction_history flightontime > prediction_history_backup.sql
```

#### Backup Automatizado (Recomendado)

```bash
#!/bin/bash
# backup-database.sh

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/flightontime_$DATE.sql"

docker exec flightontime-postgres pg_dump -U flightontime flightontime > $BACKUP_FILE

# Comprimir
gzip $BACKUP_FILE

# Eliminar backups antiguos (> 30 días)
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
```

### Restauración

```bash
# Restaurar desde backup
docker exec -i flightontime-postgres psql -U flightontime flightontime < backup.sql
```

---

## 📈 Monitoreo de Base de Datos

### Consultas Útiles para Monitoreo

#### Tamaño de la Tabla

```sql
SELECT 
    pg_size_pretty(pg_total_relation_size('prediction_history')) as total_size,
    pg_size_pretty(pg_relation_size('prediction_history')) as table_size,
    pg_size_pretty(pg_indexes_size('prediction_history')) as indexes_size;
```

#### Conteo de Registros

```sql
SELECT COUNT(*) as total_predicciones FROM prediction_history;
```

#### Distribución por Aerolínea

```sql
SELECT 
    aerolinea,
    COUNT(*) as total,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM prediction_history), 2) as porcentaje
FROM prediction_history
GROUP BY aerolinea
ORDER BY total DESC;
```

#### Predicciones por Batch

```sql
SELECT 
    batch_id,
    COUNT(*) as total_predicciones
FROM prediction_history
WHERE batch_id IS NOT NULL
GROUP BY batch_id
ORDER BY total_predicciones DESC;
```

---

## 🚀 Mejoras Futuras

### Consideraciones para Escalabilidad

1. **Particionamiento por Fecha**: Para tablas con millones de registros
2. **Read Replicas**: Para distribuir carga de lectura
3. **Caché de Estadísticas**: Redis para estadísticas frecuentes
4. **Compresión**: Para reducir espacio en disco
5. **Archivado Automático**: Mover datos antiguos a almacenamiento frío

---

## 📚 Referencias

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Spring Data JPA Documentation](https://spring.io/projects/spring-data-jpa)
- [HikariCP Configuration](https://github.com/brettwooldridge/HikariCP)

---

**© 2026 FlightOnTime - Oracle Enterprise Partner**
