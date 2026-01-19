#!/bin/bash
# ============================================================================
# SCRIPT DE DESPLIEGUE A OCI - FLIGHTONTIME
# ============================================================================

set -e

echo "=============================================================================="
echo "DESPLIEGUE DE FLIGHTONTIME A ORACLE CLOUD INFRASTRUCTURE"
echo "=============================================================================="

# Variables
REGION="${OCI_REGION:-us-ashburn-1}"
NAMESPACE="${OCI_NAMESPACE}"
COMPARTMENT_ID="${OCI_COMPARTMENT_ID}"

# Verificar variables requeridas
if [ -z "$NAMESPACE" ] || [ -z "$COMPARTMENT_ID" ]; then
    echo "❌ Error: OCI_NAMESPACE y OCI_COMPARTMENT_ID deben estar configurados"
    exit 1
fi

echo "📍 Región: $REGION"
echo "📦 Namespace: $NAMESPACE"
echo "🏢 Compartment: $COMPARTMENT_ID"

# 1. Construir imágenes Docker
echo ""
echo "🔨 Construyendo imágenes Docker..."
docker-compose build

# 2. Tag imágenes para OCIR
echo ""
echo "🏷️  Taggeando imágenes para OCIR..."
docker tag flightontime-backend:latest ${REGION}.ocir.io/${NAMESPACE}/flightontime-backend:latest
docker tag flightontime-ml:latest ${REGION}.ocir.io/${NAMESPACE}/flightontime-ml:latest
docker tag flightontime-frontend:latest ${REGION}.ocir.io/${NAMESPACE}/flightontime-frontend:latest

# 3. Push a OCIR
echo ""
echo "📤 Subiendo imágenes a OCIR..."
docker push ${REGION}.ocir.io/${NAMESPACE}/flightontime-backend:latest
docker push ${REGION}.ocir.io/${NAMESPACE}/flightontime-ml:latest
docker push ${REGION}.ocir.io/${NAMESPACE}/flightontime-frontend:latest

# 4. Aplicar configuración Kubernetes (si aplica)
if [ -f "kubernetes/deployment.yaml" ]; then
    echo ""
    echo "🚀 Aplicando configuración Kubernetes..."
    kubectl apply -f kubernetes/
fi

echo ""
echo "✅ Despliegue completado exitosamente!"
