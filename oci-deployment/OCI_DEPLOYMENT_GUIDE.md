# ============================================================================
# GUÍA DE DESPLIEGUE EN ORACLE CLOUD INFRASTRUCTURE (OCI)
# ============================================================================
# Guía completa paso a paso para desplegar FlightOnTime en OCI
# Oracle Enterprise Partner | Sistema de Misión Crítica
# ============================================================================

![OCI](https://img.shields.io/badge/OCI-Oracle%20Cloud-orange)
![Versión](https://img.shields.io/badge/Versión-1.0.0-blue)

## 📋 Tabla de Contenidos

1. [Prerrequisitos y Setup OCI](#1-prerrequisitos-y-setup-oci)
2. [Infraestructura como Código](#2-infraestructura-como-código)
3. [Configuración de Recursos OCI](#3-configuración-de-recursos-oci)
4. [Despliegue de la Aplicación](#4-despliegue-de-la-aplicación)
5. [Base de Datos y Persistencia](#5-base-de-datos-y-persistencia)
6. [Networking y Seguridad](#6-networking-y-seguridad)
7. [Monitoreo y Observabilidad](#7-monitoreo-y-observabilidad)
8. [CI/CD Pipeline](#8-cicd-pipeline)
9. [Mantenimiento y Operaciones](#9-mantenimiento-y-operaciones)
10. [Optimización de Costos](#10-optimización-de-costos)

---

## 1. Prerrequisitos y Setup OCI

### 1.1 Cuenta OCI y Configuración Inicial

#### Crear Cuenta Oracle Cloud

1. Visitar https://cloud.oracle.com
2. Crear cuenta gratuita (Always Free tier disponible)
3. Verificar email y completar registro

#### Configurar Compartment

```bash
# Usar OCI Console o CLI
oci iam compartment create \
  --compartment-id <root-compartment-id> \
  --name flightontime-compartment \
  --description "Compartment para FlightOnTime"
```

#### Setup de Usuario y Permisos

Crear usuario de servicio para automatización:

```bash
# Crear usuario
oci iam user create \
  --name flightontime-service-user \
  --description "Usuario de servicio para FlightOnTime"

# Crear grupo
oci iam group create \
  --name flightontime-admins \
  --description "Administradores de FlightOnTime"

# Asignar políticas
oci iam policy create \
  --compartment-id <compartment-id> \
  --name flightontime-policy \
  --statements '["Allow group flightontime-admins to manage all-resources in compartment flightontime-compartment"]'
```

#### Instalar OCI CLI

```bash
# Windows (PowerShell)
# Descargar desde: https://github.com/oracle/oci-cli/releases
# O usar pip
pip install oci-cli

# Verificar instalación
oci --version
```

#### Configurar Autenticación

```bash
# Configurar OCI CLI
oci setup config

# Seguir las instrucciones:
# - Enter a location for your config
# - Enter your user OCID
# - Enter your tenancy OCID
# - Enter your region
# - Enter your API key
```

### 1.2 Estimación de Costos

#### Always Free Tier

**Recursos Always Free**:
- 2 Compute Instances (VM.Standard.E2.1.Micro)
- 2 Autonomous Databases (1 OCPU, 1 TB storage)
- 10 GB Object Storage
- 10 TB Data Transfer Out

#### Estimación Mensual (Fuera de Always Free)

| Recurso | Especificación | Costo Aproximado/Mes |
|---------|---------------|---------------------|
| Compute Instance | VM.Standard.E4.Flex (2 OCPU, 16 GB RAM) | $60-80 |
| Autonomous Database | 2 OCPU, 1 TB | $200-300 |
| Load Balancer | Standard | $20-30 |
| Object Storage | 100 GB | $2-3 |
| **TOTAL** | | **$282-413/mes** |

**Nota**: Costos varían por región y uso real.

### 1.3 Topología Recomendada

```mermaid
graph TB
    Internet[Internet]
    LB[Application Load Balancer]
    VCN[Virtual Cloud Network]
    
    subgraph Public Subnet
        Bastion[Bastion Host]
        Frontend[Frontend Nginx]
    end
    
    subgraph Private Subnet
        Backend[Backend Spring Boot]
        MLService[ML Service]
    end
    
    subgraph Database Subnet
        DB[(Autonomous Database)]
    end
    
    Internet --> LB
    LB --> Frontend
    Frontend --> Backend
    Backend --> MLService
    Backend --> DB
    Bastion --> Backend
    Bastion --> MLService
```

---

## 2. Infraestructura como Código

### 2.1 Terraform Configuration

Ver archivos en: `terraform/`

#### main.tf

```hcl
terraform {
  required_version = ">= 1.0"
  
  required_providers {
    oci = {
      source  = "oracle/oci"
      version = "~> 5.0"
    }
  }
  
  backend "s3" {
    # Configurar backend remoto en OCI Object Storage
    bucket   = "flightontime-terraform-state"
    key      = "terraform.tfstate"
    region   = "us-ashburn-1"
    endpoint = "https://namespace.compat.objectstorage.us-ashburn-1.oraclecloud.com"
  }
}

provider "oci" {
  tenancy_ocid     = var.tenancy_ocid
  user_ocid        = var.user_ocid
  fingerprint      = var.fingerprint
  private_key_path = var.private_key_path
  region           = var.region
}
```

#### variables.tf

```hcl
variable "tenancy_ocid" {
  description = "OCID del tenancy"
  type        = string
}

variable "compartment_ocid" {
  description = "OCID del compartment"
  type        = string
}

variable "region" {
  description = "Región de OCI"
  type        = string
  default     = "us-ashburn-1"
}

variable "vcn_cidr" {
  description = "CIDR block para VCN"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block para subnet pública"
  type        = string
  default     = "10.0.1.0/24"
}

variable "private_subnet_cidr" {
  description = "CIDR block para subnet privada"
  type        = string
  default     = "10.0.2.0/24"
}
```

### 2.2 Scripts de Automatización

Ver scripts en: `scripts/`

---

## 3. Configuración de Recursos OCI

### 3.1 Networking (VCN)

#### Virtual Cloud Network

```hcl
resource "oci_core_vcn" "flightontime_vcn" {
  compartment_id = var.compartment_ocid
  cidr_blocks     = [var.vcn_cidr]
  display_name    = "flightontime-vcn"
  dns_label       = "flightontime"
}
```

#### Subnets

```hcl
# Subnet Pública
resource "oci_core_subnet" "public_subnet" {
  compartment_id    = var.compartment_ocid
  vcn_id            = oci_core_vcn.flightontime_vcn.id
  cidr_block        = var.public_subnet_cidr
  display_name      = "flightontime-public-subnet"
  dns_label         = "public"
  security_list_ids = [oci_core_security_list.public_security_list.id]
  route_table_id    = oci_core_route_table.public_route_table.id
}

# Subnet Privada
resource "oci_core_subnet" "private_subnet" {
  compartment_id    = var.compartment_ocid
  vcn_id            = oci_core_vcn.flightontime_vcn.id
  cidr_block        = var.private_subnet_cidr
  display_name      = "flightontime-private-subnet"
  dns_label         = "private"
  security_list_ids = [oci_core_security_list.private_security_list.id]
  route_table_id    = oci_core_route_table.private_route_table.id
  prohibit_public_ip_on_vnic = true
}
```

#### Internet Gateway

```hcl
resource "oci_core_internet_gateway" "igw" {
  compartment_id = var.compartment_ocid
  vcn_id         = oci_core_vcn.flightontime_vcn.id
  display_name   = "flightontime-igw"
  enabled        = true
}
```

#### NAT Gateway

```hcl
resource "oci_core_nat_gateway" "nat_gateway" {
  compartment_id = var.compartment_ocid
  vcn_id         = oci_core_vcn.flightontime_vcn.id
  display_name   = "flightontime-nat"
}
```

#### Security Lists

```hcl
# Security List Pública
resource "oci_core_security_list" "public_security_list" {
  compartment_id = var.compartment_ocid
  vcn_id         = oci_core_vcn.flightontime_vcn.id
  display_name   = "flightontime-public-sl"

  ingress_security_rules {
    protocol    = "6" # TCP
    source      = "0.0.0.0/0"
    source_type = "CIDR_BLOCK"
    
    tcp_options {
      min = 80
      max = 80
    }
  }

  ingress_security_rules {
    protocol    = "6"
    source      = "0.0.0.0/0"
    source_type = "CIDR_BLOCK"
    
    tcp_options {
      min = 443
      max = 443
    }
  }

  egress_security_rules {
    protocol         = "all"
    destination      = "0.0.0.0/0"
    destination_type = "CIDR_BLOCK"
  }
}

# Security List Privada
resource "oci_core_security_list" "private_security_list" {
  compartment_id = var.compartment_ocid
  vcn_id         = oci_core_vcn.flightontime_vcn.id
  display_name   = "flightontime-private-sl"

  ingress_security_rules {
    protocol    = "6"
    source      = var.public_subnet_cidr
    source_type = "CIDR_BLOCK"
    
    tcp_options {
      min = 8080
      max = 8080
    }
  }

  ingress_security_rules {
    protocol    = "6"
    source      = var.private_subnet_cidr
    source_type = "CIDR_BLOCK"
    
    tcp_options {
      min = 8001
      max = 8001
    }
  }

  egress_security_rules {
    protocol         = "all"
    destination      = "0.0.0.0/0"
    destination_type = "CIDR_BLOCK"
  }
}
```

### 3.2 Compute Instances

#### Instancia para Backend

```hcl
resource "oci_core_instance" "backend_instance" {
  compartment_id      = var.compartment_ocid
  availability_domain = data.oci_identity_availability_domains.ads.availability_domains[0].name
  display_name        = "flightontime-backend"
  shape               = "VM.Standard.E4.Flex"
  
  shape_config {
    ocpus         = 2
    memory_in_gbs = 16
  }

  create_vnic_details {
    subnet_id        = oci_core_subnet.private_subnet.id
    assign_public_ip = false
    display_name     = "flightontime-backend-vnic"
  }

  source_details {
    source_type = "image"
    source_id   = data.oci_core_images.ubuntu_images.images[0].id
  }

  metadata = {
    ssh_authorized_keys = file(var.ssh_public_key_path)
    user_data          = base64encode(file("${path.module}/cloud-init/backend.yaml"))
  }
}
```

#### Instancia para ML Service

```hcl
resource "oci_core_instance" "ml_service_instance" {
  compartment_id      = var.compartment_ocid
  availability_domain = data.oci_identity_availability_domains.ads.availability_domains[0].name
  display_name        = "flightontime-ml-service"
  shape               = "VM.Standard.E4.Flex"
  
  shape_config {
    ocpus         = 4
    memory_in_gbs = 32  # Más memoria para el modelo ML
  }

  create_vnic_details {
    subnet_id        = oci_core_subnet.private_subnet.id
    assign_public_ip = false
    display_name     = "flightontime-ml-vnic"
  }

  source_details {
    source_type = "image"
    source_id   = data.oci_core_images.ubuntu_images.images[0].id
  }

  metadata = {
    ssh_authorized_keys = file(var.ssh_public_key_path)
    user_data          = base64encode(file("${path.module}/cloud-init/ml-service.yaml"))
  }
}
```

### 3.3 Database (PostgreSQL)

#### Autonomous Database

```hcl
resource "oci_database_autonomous_database" "flightontime_db" {
  compartment_id           = var.compartment_ocid
  db_name                 = "flightontime"
  display_name            = "FlightOnTime Database"
  admin_password          = var.db_admin_password
  db_workload             = "OLTP"
  is_free_tier            = true
  license_model           = "LICENSE_INCLUDED"
  cpu_core_count          = 1
  data_storage_size_in_tbs = 1
}
```

### 3.4 Load Balancer

```hcl
resource "oci_load_balancer_load_balancer" "flightontime_lb" {
  compartment_id = var.compartment_ocid
  display_name   = "flightontime-lb"
  shape          = "flexible"
  is_private     = false

  shape_details {
    minimum_bandwidth_in_mbps = 10
    maximum_bandwidth_in_mbps = 10
  }

  subnet_ids = [
    oci_core_subnet.public_subnet.id
  ]
}
```

---

## 4. Despliegue de la Aplicación

### 4.1 Container Registry (OCIR)

#### Configurar OCIR

```bash
# Login a OCIR
docker login <region-key>.ocir.io
# Usuario: <tenancy-namespace>/<username>
# Password: <auth-token>
```

#### Push de Imágenes

```bash
# Tag imágenes
docker tag flightontime-backend:latest <region>.ocir.io/<namespace>/flightontime-backend:latest
docker tag flightontime-ml:latest <region>.ocir.io/<namespace>/flightontime-ml:latest
docker tag flightontime-frontend:latest <region>.ocir.io/<namespace>/flightontime-frontend:latest

# Push
docker push <region>.ocir.io/<namespace>/flightontime-backend:latest
docker push <region>.ocir.io/<namespace>/flightontime-ml:latest
docker push <region>.ocir.io/<namespace>/flightontime-frontend:latest
```

### 4.2 Container Instances

Ver configuración en: `kubernetes/container-instances.yaml`

### 4.3 Kubernetes (OKE)

Ver configuraciones en: `kubernetes/`

---

## 5. Base de Datos y Persistencia

### 5.1 Autonomous Database Configuration

Ver sección 3.3 para configuración Terraform.

### 5.2 Connection String

```properties
spring.datasource.url=jdbc:postgresql://<db-host>:1521/flightontime?TNS_ADMIN=/wallet
spring.datasource.username=ADMIN
spring.datasource.password=${DB_PASSWORD}
```

### 5.3 Data Migration

Ver script: `scripts/migrate-data.sh`

---

## 6. Networking y Seguridad

### 6.1 Security Configuration

Ver Security Lists en sección 3.1.

### 6.2 DNS y Certificados SSL

```hcl
# DNS Zone
resource "oci_dns_zone" "flightontime_zone" {
  compartment_id = var.compartment_ocid
  name           = "flightontime.com"
  zone_type      = "PRIMARY"
}

# DNS Record
resource "oci_dns_record" "flightontime_record" {
  zone_name_or_id = oci_dns_zone.flightontime_zone.id
  domain          = "app.flightontime.com"
  rtype           = "A"
  rdata           = oci_load_balancer_load_balancer.flightontime_lb.ip_address_details[0].ip_address
  ttl             = 300
}
```

---

## 7. Monitoreo y Observabilidad

### 7.1 OCI Monitoring

```hcl
# Alarm para CPU alta
resource "oci_monitoring_alarm" "high_cpu" {
  compartment_id        = var.compartment_ocid
  display_name          = "High CPU Usage"
  is_enabled            = true
  metric_compartment_id = var.compartment_ocid
  namespace             = "oci_computeagent"
  query                 = "CpuUtilization[1m].mean() > 80"
  severity              = "CRITICAL"
}
```

---

## 8. CI/CD Pipeline

### 8.1 GitHub Actions

Ver: `.github/workflows/deploy-oci.yml`

---

## 9. Mantenimiento y Operaciones

### 9.1 Backup y Disaster Recovery

Ver script: `scripts/backup-script.sh`

---

## 10. Optimización de Costos

### 10.1 Always Free Resources

- 2 Compute Instances (VM.Standard.E2.1.Micro)
- 2 Autonomous Databases
- 10 GB Object Storage

### 10.2 Budget y Alertas

```hcl
resource "oci_budget_budget" "flightontime_budget" {
  compartment_id   = var.compartment_ocid
  display_name     = "FlightOnTime Budget"
  amount           = 500
  reset_period     = "MONTHLY"
  
  target_type = "COMPARTMENT"
  targets     = [var.compartment_ocid]
}
```

---

## 📚 Referencias

- [OCI Documentation](https://docs.oracle.com/en-us/iaas/Content/GSG/Concepts/baremetalintro.htm)
- [Terraform OCI Provider](https://registry.terraform.io/providers/oracle/oci/latest/docs)

---

**© 2026 FlightOnTime - Oracle Enterprise Partner**
