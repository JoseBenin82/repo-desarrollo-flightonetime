# ============================================================================
# MONITOREO Y OBSERVABILIDAD - FLIGHTONTIME
# ============================================================================
# Guía completa de monitoreo, métricas y observabilidad
# Oracle Enterprise Partner | Sistema de Misión Crítica
# ============================================================================

![Versión](https://img.shields.io/badge/Versión-1.0.0-blue)

## 📋 Tabla de Contenidos

1. [Visión General](#-visión-general)
2. [Health Checks](#-health-checks)
3. [Logging Estructurado](#-logging-estructurado)
4. [Métricas](#-métricas)
5. [Alertas](#-alertas)
6. [Dashboards](#-dashboards)

---

## 🎯 Visión General

FlightOnTime implementa monitoreo en múltiples niveles:
- **Health Checks**: Verificación de disponibilidad
- **Logging**: Registro estructurado de eventos
- **Métricas**: Medición de performance (futuro)
- **Tracing**: Seguimiento de requests (futuro)

---

## ❤️ Health Checks

### Backend

**Endpoint**: `GET /api/health`

**Respuesta**:
```json
{
  "status": "UP",
  "service": "FlightOnTime Backend",
  "version": "1.0.0",
  "timestamp": 1735143379000
}
```

### ML Service

**Endpoint**: `GET /health`

**Respuesta**:
```json
{
  "status": "healthy",
  "modelo": "cargado",
  "timestamp": "2026-01-16T16:56:35Z"
}
```

### Docker Health Checks

```yaml
healthcheck:
  test: ["CMD", "wget", "--spider", "http://localhost:8080/api/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 60s
```

---

## 📝 Logging Estructurado

### Backend (Spring Boot)

```java
logger.info("✅ Recibida solicitud de predicción: {} {} → {}",
    request.getAerolinea(),
    request.getOrigen(),
    request.getDestino());
```

### ML Service (Python)

```python
logger.info(
    "Predicción completada",
    extra={
        "ruta": f"{request.origen}->{request.destino}",
        "prediccion": prediccion,
        "probabilidad": probabilidad_retraso
    }
)
```

---

## 📊 Métricas (Recomendado para Producción)

### Spring Actuator

```xml
<!-- pom.xml -->
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-actuator</artifactId>
</dependency>
<dependency>
    <groupId>io.micrometer</groupId>
    <artifactId>micrometer-registry-prometheus</artifactId>
</dependency>
```

### Métricas Expuestas

- `http.server.requests`: Requests HTTP
- `jvm.memory.used`: Uso de memoria
- `jvm.gc.pause`: Pausas de GC
- `hikari.connections.active`: Conexiones activas a BD

---

## 🚨 Alertas

### Alertas Recomendadas

1. **Servicio Down**: Health check falla 3 veces consecutivas
2. **Alta Latencia**: Tiempo de respuesta > 5 segundos
3. **Error Rate**: Tasa de errores > 5%
4. **Memoria Alta**: Uso de memoria > 80%

---

## 📈 Dashboards

### Dashboard OCI (Recomendado)

Ver: [OCI_DEPLOYMENT_GUIDE.md](../oci-deployment/OCI_DEPLOYMENT_GUIDE.md)

---

**© 2026 FlightOnTime - Oracle Enterprise Partner**
