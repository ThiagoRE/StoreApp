#!/usr/bin/env bash

# ==============================================================================
# Script de Despliegue Automatizado para VPS Hostinger (Docker & Docker Compose)
# Proyecto: Startup E-Commerce C2M Colombia
# ==============================================================================

set -e

GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${CYAN}=====================================================${NC}"
echo -e "${CYAN} Iniciando Despliegue de Proyecto C2M en VPS Hostinger${NC}"
echo -e "${CYAN}=====================================================${NC}"

# 1. Configuración del Kernel de Linux para OpenSearch
echo -e "\n${YELLOW}[1/5] Verificando parámetros del kernel Linux (vm.max_map_count)...${NC}"
CURRENT_MAP_COUNT=$(sysctl -n vm.max_map_count 2>/dev/null || echo 0)
if [ "$CURRENT_MAP_COUNT" -lt 262144 ]; then
    echo -e "${YELLOW}Ajustando vm.max_map_count a 262144 para OpenSearch...${NC}"
    if [ "$(id -u)" -eq 0 ]; then
        sysctl -w vm.max_map_count=262144
        echo "vm.max_map_count=262144" >> /etc/sysctl.conf 2>/dev/null || true
    else
        sudo sysctl -w vm.max_map_count=262144 || echo -e "${RED}Warning: No se pudo ajustar sysctl vm.max_map_count sin sudo.${NC}"
    fi
else
    echo -e "${GREEN}✓ vm.max_map_count está configurado correctamente ($CURRENT_MAP_COUNT).${NC}"
fi

# 2. Verificación de Docker y Docker Compose
echo -e "\n${YELLOW}[2/5] Comprobando dependencias de Docker...${NC}"
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker no está instalado en este servidor.${NC}"
    echo "Por favor instala Docker ejecutando: curl -fsSL https://get.docker.com | sh"
    exit 1
fi

COMPOSE_CMD=""
if docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
else
    echo -e "${RED}Error: Docker Compose no está instalado.${NC}"
    echo "Instálalo vía plugin 'docker-compose-plugin' o binario docker-compose."
    exit 1
fi
echo -e "${GREEN}✓ Usando comando Docker Compose: $COMPOSE_CMD${NC}"

# 3. Verificación de Variables de Entorno (.env)
echo -e "\n${YELLOW}[3/5] Verificando archivo de entorno (.env)...${NC}"
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        echo -e "${YELLOW}No se encontró .env. Generando .env a partir de .env.example...${NC}"
        cp .env.example .env
        echo -e "${GREEN}✓ Archivo .env creado. Recuerda personalizar las contraseñas para producción.${NC}"
    else
        echo -e "${RED}Error: No se encontró .env ni .env.example.${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✓ Archivo .env presente.${NC}"
fi

# 4. Construcción y Levantamiento de Contenedores
echo -e "\n${YELLOW}[4/5] Desplegando servicios con Docker Compose...${NC}"
$COMPOSE_CMD down --remove-orphans || true
$COMPOSE_CMD up -d --build

# 5. Verificación de Estado y Salud de Contenedores
echo -e "\n${YELLOW}[5/5] Esperando a que los servicios completen su inicialización...${NC}"
sleep 5

echo -e "\n${CYAN}=====================================================${NC}"
echo -e "${GREEN} Estado de los Contenedores:${NC}"
echo -e "${CYAN}=====================================================${NC}"
$COMPOSE_CMD ps

echo -e "\n${GREEN}=====================================================${NC}"
echo -e "${GREEN} Despliegue finalizado exitosamente.${NC}"
echo -e "${GREEN} El sitio web está sirviendo en: http://<TU_IP_VPS_HOSTINGER>${NC}"
echo -e "${GREEN} API Docs disponible en: http://<TU_IP_VPS_HOSTINGER>/api/docs${NC}"
echo -e "${GREEN}=====================================================${NC}"
