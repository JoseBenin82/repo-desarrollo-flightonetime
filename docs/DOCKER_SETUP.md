# ============================================================================
# CONFIGURACIÓN DOCKER - FLIGHTONTIME
# ============================================================================
# Guía completa de configuración Docker y Docker Compose
# Oracle Enterprise Partner | Sistema de Misión Crítica
# ============================================================================

![Docker](https://img.shields.io/badge/Docker-Compose-blue)
![Versión](https://img.shields.io/badge/Versión-1.0.0-blue)

## 📋 Tabla de Contenidos

1. [Visión General](#-visión-general)
2. [Dockerfile Optimizado](#-dockerfile-optimizado)
3. [Docker Compose](#-docker-compose)
4. [Comandos Útiles](#-comandos-útiles)
5. [Optimización para Producción](#-optimización-para-producción)

---

## 🎯 Visión General

FlightOnTime utiliza Docker y Docker Compose para:
- **Containerización** de todos los servicios
- **Orquestación** automática de servicios
- **Aislamiento** de dependencias
- **Escalabilidad** horizontal
- **Despliegue** consistente en diferentes ambientes

---

## 🐳 Dockerfile Optimizado

### Backend Dockerfile

```dockerfile
# Multi-stage build para optimizar tamaño
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /app
COPY pom.xml .
COPY src ./src
RUN mvn clean package -DskipTests

FROM eclipse-temurin:17-jre-alpine
WORKDIR /app
COPY --from=build /app/target/*.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
```

### ML Service Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements y instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código y modelo
COPY main.py .
COPY airport_coords.py .
COPY random_forest_v3.joblib .

EXPOSE 8001

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
```

### Frontend Dockerfile

```dockerfile
FROM nginx:alpine

# Copiar archivos estáticos
COPY . /usr/share/nginx/html

# Copiar configuración de Nginx
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

---

## 🐙 Docker Compose

### docker-compose.yml (Desarrollo)

Ver archivo completo en: `docker-compose.yml`

### docker-compose.prod.yml (Producción)

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      - POSTGRES_DB=flightontime
      - POSTGRES_USER=flightontime
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U flightontime"]
      interval: 10s
      timeout: 5s
      retries: 5

  ml-service:
    build:
      context: ./ml-service
      dockerfile: Dockerfile
    environment:
      - OPENWEATHER_API_KEY=${OPENWEATHER_API_KEY}
    restart: always
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8001/health')"]
      interval: 30s
      timeout: 10s
      retries: 3

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      - SPRING_PROFILES_ACTIVE=prod
      - ML_SERVICE_URL=http://ml-service:8001
      - SPRING_DATASOURCE_URL=jdbc:postgresql://postgres:5432/flightontime
      - SPRING_DATASOURCE_USERNAME=flightontime
      - SPRING_DATASOURCE_PASSWORD=${POSTGRES_PASSWORD}
    depends_on:
      postgres:
        condition: service_healthy
      ml-service:
        condition: service_healthy
    restart: always

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    depends_on:
      - backend
    restart: always

volumes:
  postgres_data:
```

---

## 🛠️ Comandos Útiles

### Desarrollo

```bash
# Construir y levantar
docker-compose up --build

# Levantar en background
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener servicios
docker-compose down

# Reconstruir un servicio
docker-compose up --build backend
```

### Producción

```bash
# Usar archivo de producción
docker-compose -f docker-compose.prod.yml up -d

# Escalar servicios
docker-compose up --scale ml-service=3
```

---

## ⚡ Optimización para Producción

### Multi-stage Builds

Todos los Dockerfiles utilizan multi-stage builds para reducir tamaño de imagen.

### Health Checks

Todos los servicios incluyen health checks para orquestación automática.

### Resource Limits

```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
```

---

## 📚 Referencias

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)

---

**© 2026 FlightOnTime - Oracle Enterprise Partner**
