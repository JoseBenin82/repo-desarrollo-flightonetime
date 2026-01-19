# ============================================================================
# GUÍA DE CONFIGURACIÓN - FLIGHTONTIME
# ============================================================================
# Guía completa de configuración para todos los ambientes
# Oracle Enterprise Partner | Sistema de Misión Crítica
# ============================================================================

![Versión](https://img.shields.io/badge/Versión-1.0.0-blue)

## 📋 Tabla de Contenidos

1. [Visión General](#-visión-general)
2. [Configuración por Ambiente](#-configuración-por-ambiente)
3. [Variables de Entorno](#-variables-de-entorno)
4. [Configuración del Backend](#-configuración-del-backend)
5. [Configuración del ML Service](#-configuración-del-ml-service)
6. [Configuración de PostgreSQL](#-configuración-de-postgresql)
7. [Configuración del Frontend](#-configuración-del-frontend)
8. [Secrets Management](#-secrets-management)
9. [Configuración para OCI](#-configuración-para-oci)

---

## 🎯 Visión General

FlightOnTime utiliza configuración basada en:
- **Archivos de propiedades** (Spring Boot)
- **Variables de entorno** (Docker, producción)
- **Archivos de configuración** (Nginx, PostgreSQL)

---

## 🔧 Configuración por Ambiente

### Desarrollo Local

**Archivo**: `backend/src/main/resources/application.properties`

```properties
# Puerto del servidor
server.port=8080

# URL del servicio ML
ml.service.url=http://localhost:8001

# Timeout para llamadas al servicio ML (segundos)
ml.service.timeout=10

# Base de datos PostgreSQL
spring.datasource.url=jdbc:postgresql://localhost:5432/flightontime
spring.datasource.username=flightontime
spring.datasource.password=flightontime123
```

### Producción (Docker)

**Archivo**: `docker-compose.yml`

```yaml
environment:
  - SPRING_PROFILES_ACTIVE=prod
  - ML_SERVICE_URL=http://ml-service:8001
  - SPRING_DATASOURCE_URL=jdbc:postgresql://postgres:5432/flightontime
  - SPRING_DATASOURCE_USERNAME=flightontime
  - SPRING_DATASOURCE_PASSWORD=flightontime123
```

### Producción (OCI)

Ver: [OCI_DEPLOYMENT_GUIDE.md](../oci-deployment/OCI_DEPLOYMENT_GUIDE.md)

---

## 🌍 Variables de Entorno

### Backend

| Variable | Descripción | Default | Requerido |
|----------|-------------|---------|-----------|
| `SERVER_PORT` | Puerto del servidor | 8080 | No |
| `ML_SERVICE_URL` | URL del servicio ML | http://ml-service:8001 | Sí |
| `ML_SERVICE_TIMEOUT` | Timeout en segundos | 10 | No |
| `SPRING_DATASOURCE_URL` | URL de PostgreSQL | jdbc:postgresql://postgres:5432/flightontime | Sí |
| `SPRING_DATASOURCE_USERNAME` | Usuario de BD | flightontime | Sí |
| `SPRING_DATASOURCE_PASSWORD` | Contraseña de BD | - | Sí |
| `SPRING_PROFILES_ACTIVE` | Perfil activo | - | No |

### ML Service

| Variable | Descripción | Default | Requerido |
|----------|-------------|---------|-----------|
| `OPENWEATHER_API_KEY` | API Key de OpenWeatherMap | - | Sí |
| `PORT` | Puerto del servicio | 8001 | No |
| `MODEL_PATH` | Ruta al modelo ML | /app/random_forest_v3.joblib | No |

### PostgreSQL

| Variable | Descripción | Default | Requerido |
|----------|-------------|---------|-----------|
| `POSTGRES_DB` | Nombre de la base de datos | flightontime | No |
| `POSTGRES_USER` | Usuario | flightontime | No |
| `POSTGRES_PASSWORD` | Contraseña | - | Sí |

---

## ⚙️ Configuración del Backend

### application.properties Completo

```properties
# ============================================================================
# INFORMACIÓN DE LA APLICACIÓN
# ============================================================================
spring.application.name=flightontime-backend

# ============================================================================
# SERVIDOR
# ============================================================================
server.port=8080

# ============================================================================
# LOGGING
# ============================================================================
logging.level.root=INFO
logging.level.com.oracle.flightontime=DEBUG
logging.pattern.console=%d{yyyy-MM-dd HH:mm:ss} - %msg%n

# ============================================================================
# SERVICIO ML
# ============================================================================
ml.service.url=http://localhost:8001
ml.service.timeout=10

# ============================================================================
# BASE DE DATOS POSTGRESQL
# ============================================================================
spring.datasource.url=jdbc:postgresql://localhost:5432/flightontime
spring.datasource.username=flightontime
spring.datasource.password=flightontime123
spring.datasource.driver-class-name=org.postgresql.Driver

# Configuración de JPA/Hibernate
spring.jpa.hibernate.ddl-auto=validate
spring.jpa.show-sql=false
spring.jpa.properties.hibernate.dialect=org.hibernate.dialect.PostgreSQLDialect
spring.jpa.properties.hibernate.format_sql=true

# Configuración de conexión (HikariCP)
spring.datasource.hikari.maximum-pool-size=10
spring.datasource.hikari.minimum-idle=5
spring.datasource.hikari.connection-timeout=20000

# ============================================================================
# ACTUATOR ENDPOINTS
# ============================================================================
management.endpoints.web.exposure.include=health,info
management.endpoint.health.show-details=always

# ============================================================================
# CORS CONFIGURATION
# ============================================================================
spring.web.cors.allowed-origins=*
spring.web.cors.allowed-methods=GET,POST,PUT,DELETE,OPTIONS
spring.web.cors.allowed-headers=*
```

### Perfiles de Spring Boot

#### application-dev.properties

```properties
# Desarrollo
spring.jpa.show-sql=true
logging.level.com.oracle.flightontime=DEBUG
```

#### application-prod.properties

```properties
# Producción
spring.jpa.show-sql=false
logging.level.com.oracle.flightontime=INFO
spring.datasource.hikari.maximum-pool-size=20
```

---

## 🐍 Configuración del ML Service

### Variables de Entorno

```bash
# API Key de OpenWeatherMap
export OPENWEATHER_API_KEY="d4ce4d4589c7a7ac4343085c00c39f9b"

# Puerto del servicio
export PORT=8001

# Ruta al modelo
export MODEL_PATH="/app/random_forest_v3.joblib"
```

### Configuración en main.py

```python
import os

# API Key desde variable de entorno
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "d4ce4d4589c7a7ac4343085c00c39f9b")

# Puerto desde variable de entorno
PORT = int(os.getenv("PORT", "8001"))

# Ruta al modelo
MODEL_PATH = os.getenv("MODEL_PATH", "random_forest_v3.joblib")
```

---

## 🗄️ Configuración de PostgreSQL

### Variables de Entorno (Docker)

```yaml
environment:
  - POSTGRES_DB=flightontime
  - POSTGRES_USER=flightontime
  - POSTGRES_PASSWORD=flightontime123
```

### Configuración Avanzada

```sql
-- Ajustar parámetros de performance
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.9;
ALTER SYSTEM SET wal_buffers = '16MB';
ALTER SYSTEM SET default_statistics_target = 100;
ALTER SYSTEM SET random_page_cost = 1.1;
ALTER SYSTEM SET effective_io_concurrency = 200;
```

---

## 🎨 Configuración del Frontend

### nginx.conf

```nginx
server {
    listen 80;
    server_name localhost;
    
    root /usr/share/nginx/html;
    index index.html;
    
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # Cache para assets estáticos
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

---

## 🔐 Secrets Management

### Desarrollo Local

Usar archivos `.env` (no commitear):

```bash
# .env
OPENWEATHER_API_KEY=d4ce4d4589c7a7ac4343085c00c39f9b
POSTGRES_PASSWORD=flightontime123
JWT_SECRET=your-secret-key
```

### Producción (Docker)

Usar Docker Secrets o variables de entorno:

```yaml
secrets:
  openweather_api_key:
    external: true
  postgres_password:
    external: true

services:
  ml-service:
    secrets:
      - openweather_api_key
  postgres:
    secrets:
      - postgres_password
```

### Producción (OCI)

Usar OCI Vault:

```bash
# Crear secret en OCI Vault
oci vault secret create \
  --compartment-id <compartment-id> \
  --vault-id <vault-id> \
  --secret-name openweather-api-key \
  --secret-content-content "<api-key>"
```

---

## ☁️ Configuración para OCI

Ver documento completo: [OCI_DEPLOYMENT_GUIDE.md](../oci-deployment/OCI_DEPLOYMENT_GUIDE.md)

### Variables de Entorno en OCI

```yaml
# ConfigMap para configuración no sensible
apiVersion: v1
kind: ConfigMap
metadata:
  name: flightontime-config
data:
  ML_SERVICE_URL: "http://ml-service:8001"
  SERVER_PORT: "8080"
  SPRING_PROFILES_ACTIVE: "prod"
```

```yaml
# Secret para datos sensibles
apiVersion: v1
kind: Secret
metadata:
  name: flightontime-secrets
type: Opaque
stringData:
  OPENWEATHER_API_KEY: "<api-key>"
  POSTGRES_PASSWORD: "<password>"
```

---

## 📚 Referencias

- [Spring Boot Configuration](https://spring.io/guides/gs/spring-boot/)
- [Docker Environment Variables](https://docs.docker.com/compose/environment-variables/)
- [OCI Vault Documentation](https://docs.oracle.com/en-us/iaas/Content/KeyManagement/Concepts/keyoverview.htm)

---

**© 2026 FlightOnTime - Oracle Enterprise Partner**
