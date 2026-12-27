# Phase 10 — Cloud (AWS Solutions Architect Associate)

- **Statut** : **en réserve pour la suite** (comme prévu dans votre parcours, à attaquer après la Phase 09 — ou après l'ensemble des phases locales).
- **Objectif** : transposer toutes les briques déjà maîtrisées (réseau avancé, IaC, conteneurs, CI/CD, observabilité, sécurité) dans le cloud public AWS et préparer la certification **AWS SAA-C03**.

## Pourquoi vos acquis vont vous faire gagner un temps précieux

| Concept déjà connu / appris | Équivalent AWS |
|-----------------------------|----------------|
| Routage, VLAN, VPN, MPLS/BGP | **VPC**, Subnets, Route Tables, NAT Gateway, **Transit Gateway**, Direct Connect, Site-to-Site VPN (BGP) |
| Firewall / ACL / NetworkPolicy | **Security Groups**, **NACLs**, AWS WAF / Network Firewall |
| Docker / Kubernetes | **ECR**, **ECS**, **EKS** (et Fargate) |
| Terraform / OpenTofu (Phase 06) | Provider `hashicorp/aws` (ou CloudFormation / CDK) |
| Git / Secrets / RBAC | **IAM** (Users, Roles, Policies, moindre privilège), Secrets Manager / KMS |
| Prometheus / Grafana / Logs | **CloudWatch**, X-Ray, CloudTrail |
| Charge / Haute disponibilité | **ELB (ALB/NLB)**, Auto Scaling, Route 53, Multi-AZ |

## Ce que vous ferez quand vous ouvrirez cette phase

1. Revoir les services clés de l'examen **AWS SAA-C03** (IAM, VPC, EC2, S3, RDS/DynamoDB, ELB/ASG, Route 53, ECS/EKS, Lambda/SQS/SNS, KMS, CloudWatch).
2. *(Optionnel sans carte/facturation)* Tester les providers AWS en local avec **LocalStack**.
3. **Mini-TP cible (Free Tier avec alertes de budget activées !)** :
   - Provisionner avec **Terraform/OpenTofu** (Phase 06) un VPC propre (subnets publics + privés, IGW, tables de routage, Security Groups).
   - Déployer un conteneur ou une petite instance hébergeant `netops-api` et tout détruire proprement avec `terraform destroy` en fin de session.
   - *(Règle d'or)* : **toujours** activer un AWS Budget Alert à 5 \$ dès le premier jour.

## Ressources officielles

- Page officielle AWS SAA-C03 : https://aws.amazon.com/certification/certified-solutions-architect-associate/
- AWS Skill Builder : https://skillbuilder.aws/
- LocalStack (émulation locale) : https://docs.localstack.cloud/
