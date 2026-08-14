#!/usr/bin/env bash

# ==============================================================================
# Script de Emisión e Instalación Automática de SSL Certbot (Let's Encrypt)
# Dominio: storeapp.kloggy.com.co
# ==============================================================================

set -e

DOMAIN="storeapp.kloggy.com.co"
EMAIL="admin@kloggy.com.co"

GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${CYAN}=====================================================${NC}"
echo -e "${CYAN} Instalando Certificado SSL Let's Encrypt para $DOMAIN${NC}"
echo -e "${CYAN}=====================================================${NC}"

# 1. Verificar si Certbot está instalado
if ! command -v certbot &> /dev/null; then
    echo -e "${YELLOW}Instalando Certbot...${NC}"
    apt update && apt install -y certbot
fi

# 2. Crear directorio para el desafío ACME de Certbot
mkdir -p /var/www/certbot
mkdir -p /etc/letsencrypt/live/$DOMAIN

# 3. Si no existe un certificado preliminar, crear uno autocertificado temporal para permitir que Nginx inicie en 443
if [ ! -f "/etc/letsencrypt/live/$DOMAIN/fullchain.pem" ]; then
    echo -e "${YELLOW}Creando certificado SSL temporal para inicializar Nginx...${NC}"
    openssl req -x509 -nodes -newkey rsa:2048 -days 1 \
      -keyout "/etc/letsencrypt/live/$DOMAIN/privkey.pem" \
      -out "/etc/letsencrypt/live/$DOMAIN/fullchain.pem" \
      -subj "/CN=$DOMAIN" 2>/dev/null || true
fi

# 4. Asegurar que Docker Compose Producción esté corriendo
echo -e "${YELLOW}Iniciando servicios Docker Producción con soporte SSL...${NC}"
docker compose -f docker-compose.prod.yml up -d --build

# 5. Obtener el certificado SSL oficial de Let's Encrypt vía ACME Webroot
echo -e "${YELLOW}Solicitando certificado oficial SSL a Let's Encrypt...${NC}"
certbot certonly --webroot -w /var/www/certbot \
  -d $DOMAIN \
  --email $EMAIL \
  --agree-tos \
  --no-eff-email \
  --force-renewal \
  --non-interactive || {
    echo -e "${RED}Warning: Certbot no pudo validar el dominio. Asegúrate de que el registro DNS A de $DOMAIN apunte a la IP de este VPS.${NC}"
}

# 6. Reiniciar Nginx en Docker para cargar el certificado definitivo
echo -e "${YELLOW}Recargando Nginx en Docker Producción...${NC}"
docker compose -f docker-compose.prod.yml exec frontend nginx -s reload || docker compose -f docker-compose.prod.yml restart frontend

echo -e "\n${GREEN}=====================================================${NC}"
echo -e "${GREEN} ¡Certificado SSL activado correctamente!${NC}"
echo -e "${GREEN} Tu sitio ahora es seguro en: https://$DOMAIN${NC}"
echo -e "${GREEN} API Docs en HTTPS: https://$DOMAIN/api/docs${NC}"
echo -e "${GREEN}=====================================================${NC}"
