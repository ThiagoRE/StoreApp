variable "aws_primary_region" {
  description = "Región principal de AWS para orquestación pesada y persistencia"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Ambiente de despliegue (production, staging)"
  type        = string
  default     = "production"
}

variable "vpc_cidr" {
  description = "Bloque CIDR de la VPC principal"
  type        = string
  default     = "10.0.0.0/16"
}

variable "local_zone_bogota_cidr" {
  description = "Bloque CIDR de la subred en la AWS Local Zone Bogotá"
  type        = string
  default     = "10.0.1.0/24"
}

variable "primary_region_a_cidr" {
  description = "Bloque CIDR de la subred principal A en us-east-1"
  type        = string
  default     = "10.0.10.0/24"
}

variable "primary_region_b_cidr" {
  description = "Bloque CIDR de la subred principal B en us-east-1"
  type        = string
  default     = "10.0.20.0/24"
}

variable "instance_type_local_zone" {
  description = "Tipo de instancia EC2 para cómputo local en Bogotá"
  type        = string
  default     = "t3.medium"
}
