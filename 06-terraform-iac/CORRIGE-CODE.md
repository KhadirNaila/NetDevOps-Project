# Phase 06 — Infrastructure as Code (Terraform / OpenTofu) (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Commandes de préparation / TP

### Installation OpenTofu (WSL2 Ubuntu)

```bash
# Option rapide OpenTofu sous Ubuntu WSL2
curl --proto '=https' --tlsv1.2 -fsSL https://get.opentofu.org/install-opentofu.sh -o install-opentofu.sh
chmod +x install-opentofu.sh && ./install-opentofu.sh --install-method deb
rm install-opentofu.sh
tofu version
# (Toutes les commandes ci-dessous fonctionnent à l'identique avec `terraform`.)
```

## Code du corrigé

### infra/versions.tf

```hcl
terraform {
  required_version = ">= 1.6.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  # Utilise par défaut le socket local unix:///var/run/docker.sock
}
```

### infra/variables.tf

```hcl
variable "env_name" {
  description = "Nom de l'environnement (dev, staging, lab)"
  type        = string
  default     = "dev"
}

variable "api_port" {
  description = "Port expose sur la machine hote"
  type        = number
  default     = 8081

  validation {
    condition     = var.api_port >= 1024 && var.api_port <= 65535
    error_message = "api_port doit etre compris entre 1024 et 65535."
  }
}

variable "api_image" {
  description = "Image Docker locale de l'API NetOps"
  type        = string
  default     = "netops-api:0.1.0"
}
```

### infra/main.tf

```hcl
resource "docker_network" "netops" {
  name   = "netops-tf-${var.env_name}"
  driver = "bridge"
}

resource "docker_volume" "netops_data" {
  name = "netops-data-${var.env_name}"
}

resource "docker_image" "api" {
  name         = var.api_image
  keep_locally = true # ne pas supprimer l'image buildée lors du destroy
}

resource "docker_container" "api" {
  name  = "netops-api-${var.env_name}"
  image = docker_image.api.image_id

  restart = "unless-stopped"

  env = [
    "ENV_NAME=${var.env_name}",
    "INVENTORY_PATH=/app/data/routers.yaml",
  ]

  ports {
    internal = 8000
    external = var.api_port
  }

  networks_advanced {
    name = docker_network.netops.name
  }

  volumes {
    volume_name    = docker_volume.netops_data.name
    container_path = "/app/runtime"
  }
}
```

### infra/outputs.tf

```hcl
output "api_url" {
  description = "URL locale de l'API"
  value       = "http://localhost:${var.api_port}"
}

output "container_name" {
  value = docker_container.api.name
}

output "network_id" {
  value = docker_network.netops.id
}
```

### infra/dev.tfvars

```hcl
env_name = "dev"
api_port = 8082
```
