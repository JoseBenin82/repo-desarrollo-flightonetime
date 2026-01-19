# ============================================================================
# ARQUITECTURA DE DESPLIEGUE - FLIGHTONTIME
# ============================================================================
# Arquitectura de despliegue para Oracle Cloud Infrastructure
# Oracle Enterprise Partner | Sistema de Misión Crítica
# ============================================================================

![OCI](https://img.shields.io/badge/OCI-Oracle%20Cloud-orange)
![Versión](https://img.shields.io/badge/Versión-1.0.0-blue)

## 📋 Tabla de Contenidos

1. [Visión General](#-visión-general)
2. [Diagrama de Arquitectura OCI](#-diagrama-de-arquitectura-oci)
3. [Consideraciones de Escalabilidad](#-consideraciones-de-escalabilidad)
4. [Estrategia de Alta Disponibilidad](#-estrategia-de-alta-disponibilidad)
5. [Topología de Red](#-topología-de-red)

---

## 🎯 Visión General

FlightOnTime se despliega en OCI utilizando:
- **Compute Instances** para servicios de aplicación
- **Autonomous Database** para persistencia
- **Load Balancer** para distribución de carga
- **Container Instances o OKE** para orquestación

---

## 🏗️ Diagrama de Arquitectura OCI

```mermaid
graph TB
    Internet[Internet]
    LB[Application Load Balancer]
    
    subgraph VCN[Virtual Cloud Network]
        subgraph PublicSubnet[Public Subnet]
            Bastion[Bastion Host]
            Frontend[Frontend Nginx<br/>Container Instances]
        end
        
        subgraph PrivateSubnet[Private Subnet]
            Backend[Backend Spring Boot<br/>Compute Instances]
            MLService[ML Service<br/>Compute Instances]
        end
        
        subgraph DatabaseSubnet[Database Subnet]
            DB[(Autonomous Database<br/>PostgreSQL)]
        end
    end
    
    Internet --> LB
    LB --> Frontend
    Frontend --> Backend
    Backend --> MLService
    Backend --> DB
    Bastion -.-> Backend
    Bastion -.-> MLService
```

---

## 📈 Consideraciones de Escalabilidad

### Escalabilidad Horizontal

- **Backend**: Múltiples instancias detrás del Load Balancer
- **ML Service**: Escalado según carga de predicciones
- **Frontend**: Múltiples réplicas para alta disponibilidad

### Auto-scaling

Configurar auto-scaling basado en:
- CPU utilization > 70%
- Memory utilization > 80%
- Request rate > 1000 req/min

---

## 🔄 Estrategia de Alta Disponibilidad

### Multi-Availability Domain

Desplegar instancias en múltiples Availability Domains para redundancia.

### Health Checks

- Load Balancer health checks cada 30 segundos
- Auto-replacement de instancias no saludables

---

## 🌐 Topología de Red

### VCN Structure

- **Public Subnet**: Frontend, Load Balancer, Bastion
- **Private Subnet**: Backend, ML Service
- **Database Subnet**: Autonomous Database (privado)

### Security Lists

Ver configuración completa en: [OCI_DEPLOYMENT_GUIDE.md](../oci-deployment/OCI_DEPLOYMENT_GUIDE.md)

---

**© 2026 FlightOnTime - Oracle Enterprise Partner**
