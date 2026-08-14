# Infrastructure as Code (IaC) - AWS Local Zone Bogotá Topology
# Region Core: us-east-1 (N. Virginia)
# Local Zone: us-east-1-bog-1a (Bogotá, Colombia - Latency <10ms)

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_primary_region
}

# 1. VPC Principal Híbrida
resource "aws_vpc" "c2m_vpc" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name        = "c2m-ecommerce-vpc-colombia"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# 2. Subred en AWS Local Zone Bogotá (us-east-1-bog-1a) para APIs de ultrabaja latencia
resource "aws_subnet" "local_zone_bogota" {
  vpc_id                  = aws_vpc.c2m_vpc.id
  cidr_block              = var.local_zone_bogota_cidr
  availability_zone       = "us-east-1-bog-1a"
  map_public_ip_on_launch = true

  tags = {
    Name          = "c2m-subnet-localzone-bogota"
    Zone          = "Bogota-LocalZone"
    LatencyTarget = "<10ms"
  }
}

# 3. Subredes en Región Principal (us-east-1a / us-east-1b)
resource "aws_subnet" "primary_region_a" {
  vpc_id            = aws_vpc.c2m_vpc.id
  cidr_block        = var.primary_region_a_cidr
  availability_zone = "${var.aws_primary_region}a"

  tags = {
    Name = "c2m-subnet-primary-us-east-1a"
  }
}

resource "aws_subnet" "primary_region_b" {
  vpc_id            = aws_vpc.c2m_vpc.id
  cidr_block        = var.primary_region_b_cidr
  availability_zone = "${var.aws_primary_region}b"

  tags = {
    Name = "c2m-subnet-primary-us-east-1b"
  }
}

# 4. Internet Gateway
resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.c2m_vpc.id

  tags = {
    Name = "c2m-igw-colombia"
  }
}

# 5. Security Group Backend & API Gateways
resource "aws_security_group" "backend_sg" {
  name        = "c2m-backend-sg"
  description = "Seguridad perimetral para servicios C2M en Bogotá Local Zone"
  vpc_id      = aws_vpc.c2m_vpc.id

  ingress {
    description = "HTTP API Gateway"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS API Gateway"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "c2m-security-group-bogota"
  }
}

# 6. Nodo de Cómputo en AWS Local Zone Bogotá
resource "aws_instance" "bogota_edge_node" {
  ami                    = "ami-0c7217cdde317cfec"
  instance_type          = var.instance_type_local_zone
  subnet_id              = aws_subnet.local_zone_bogota.id
  vpc_security_group_ids = [aws_security_group.backend_sg.id]

  user_data = <<-EOF
              #!/bin/bash
              echo "Inicializando Servidor C2M en AWS Local Zone Bogotá (<10ms)"
              yum update -y
              docker run -d -p 80:80 c2m-saas-backend:latest
              EOF

  tags = {
    Name        = "c2m-backend-localzone-bogota-01"
    Environment = var.environment
  }
}
