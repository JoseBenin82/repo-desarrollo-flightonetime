#!/bin/bash
# ============================================================================
# SCRIPT DE BACKUP - FLIGHTONTIME
# ============================================================================

set -e

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/flightontime_$DATE.sql"

echo "🔄 Iniciando backup de base de datos..."

# Crear directorio de backups si no existe
mkdir -p $BACKUP_DIR

# Backup de PostgreSQL
if [ -n "$DB_HOST" ]; then
    pg_dump -h $DB_HOST -U $DB_USER -d $DB_NAME > $BACKUP_FILE
    echo "✅ Backup completado: $BACKUP_FILE"
    
    # Comprimir
    gzip $BACKUP_FILE
    echo "✅ Backup comprimido: ${BACKUP_FILE}.gz"
    
    # Subir a OCI Object Storage (opcional)
    if [ -n "$OCI_BUCKET" ]; then
        oci os object put \
            --bucket-name $OCI_BUCKET \
            --file ${BACKUP_FILE}.gz \
            --name "backups/${DATE}.sql.gz"
        echo "✅ Backup subido a OCI Object Storage"
    fi
    
    # Eliminar backups antiguos (> 30 días)
    find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
    echo "🧹 Backups antiguos eliminados"
else
    echo "⚠️  DB_HOST no configurado, saltando backup"
fi
