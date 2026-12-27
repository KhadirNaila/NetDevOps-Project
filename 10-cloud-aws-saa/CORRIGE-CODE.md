# Phase 10 — Cloud AWS — Passerelle SAA-C03 (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Code du corrigé

### aws-vpc/versions.tf

```hcl
terraform {
  required_version = ">= 1.6.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# Configuration pointant vers LocalStack (retirer pour un vrai compte AWS)
provider "aws" {
  region                      = "eu-west-3" # Paris
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true

  endpoints {
    ec2 = "http://localhost:4566"
  }
}
```

### aws-vpc/main.tf

```hcl
resource "aws_vpc" "netops" {
  cidr_block           = "10.10.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true
  tags                 = { Name = "netops-vpc", Env = "lab" }
}

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.netops.id
  tags   = { Name = "netops-igw" }
}

resource "aws_subnet" "public_a" {
  vpc_id                  = aws_vpc.netops.id
  cidr_block              = "10.10.1.0/24"
  availability_zone       = "eu-west-3a"
  map_public_ip_on_launch = true
  tags                    = { Name = "netops-public-a" }
}

resource "aws_subnet" "private_a" {
  vpc_id            = aws_vpc.netops.id
  cidr_block        = "10.10.10.0/24"
  availability_zone = "eu-west-3a"
  tags              = { Name = "netops-private-a" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.netops.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }
  tags = { Name = "netops-public-rt" }
}

resource "aws_route_table_association" "public_a" {
  subnet_id      = aws_subnet.public_a.id
  route_table_id = aws_route_table.public.id
}

# Security Group applicatif : N'AUTORISE QUE le port 8000 depuis le VPC interne
resource "aws_security_group" "api" {
  name        = "netops-api-sg"
  description = "Acces interne vers netops-api"
  vpc_id      = aws_vpc.netops.id

  ingress {
    description = "HTTP API depuis le VPC uniquement"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = [aws_vpc.netops.cidr_block]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
```

### Exécution locale gratuite

```bash
docker run --rm -d --name localstack -p 127.0.0.1:4566:4566 localstack/localstack:latest
cd aws-vpc
tofu init && tofu plan && tofu apply -auto-approve
# Vérifier le VPC créé puis nettoyer :
tofu destroy -auto-approve
docker stop localstack
```
