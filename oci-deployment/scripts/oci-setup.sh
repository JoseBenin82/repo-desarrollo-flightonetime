#!/bin/bash
# ============================================================================
# SCRIPT DE SETUP INICIAL OCI - FLIGHTONTIME
# ============================================================================

set -e

echo "=============================================================================="
echo "SETUP INICIAL DE INFRAESTRUCTURA OCI PARA FLIGHTONTIME"
echo "=============================================================================="

# Verificar OCI CLI
if ! command -v oci &> /dev/null; then
    echo "❌ Error: OCI CLI no está instalado"
    echo "Instalar desde: https://github.com/oracle/oci-cli/releases"
    exit 1
fi

# Verificar Terraform
if ! command -v terraform &> /dev/null; then
    echo "❌ Error: Terraform no está instalado"
    exit 1
fi

echo "✅ Herramientas verificadas"

# Inicializar Terraform
echo ""
echo "🔧 Inicializando Terraform..."
cd terraform
terraform init

echo ""
echo "📋 Plan de infraestructura:"
terraform plan

echo ""
read -p "¿Desea aplicar los cambios? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    terraform apply
    echo "✅ Infraestructura creada exitosamente"
else
    echo "⚠️  Operación cancelada"
fi
