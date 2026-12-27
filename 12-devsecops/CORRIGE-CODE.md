# Phase 12 — DevSecOps : Scans, Secrets & Zero Trust (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Commandes de préparation / TP

### Installation outils DevSecOps

```bash
# Trivy (scanner images + IaC + secrets)
curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | sudo sh -s -- -b /usr/local/bin

# age (chiffrement moderne) & SOPS
sudo apt update && sudo apt install -y age
curl -LO https://github.com/getsops/sops/releases/download/v3.9.4/sops-v3.9.4.linux.amd64
sudo mv sops-v3.9.4.linux.amd64 /usr/local/bin/sops && sudo chmod +x /usr/local/bin/sops

trivy --version && sops --version && age --version
```

## Code du corrigé

### Extrait durci de k8s/02-deployment.yaml

```yaml
    spec:
      automountServiceAccountToken: false   # l'API n'a pas besoin de parler à l'API K8s !
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: netops-api:0.2.0
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
```

### Step à ajouter dans .github/workflows/ci.yml

```yaml
      - name: Scanner l'image avec Trivy
        uses: aquasecurity/trivy-action@0.28.0
        with:
          image-ref: ${{ steps.meta.outputs.image }}:${{ steps.meta.outputs.sha_tag }}
          format: table
          exit-code: "1"          # fait échouer la CI si CRITICAL trouvé !
          ignore-unfixed: true
          severity: "CRITICAL"
```

### k8s/06-networkpolicy.yaml

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
  namespace: netops
spec:
  podSelector: {}       # s'applique à TOUS les pods du namespace netops
  policyTypes:
    - Ingress
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-monitoring-to-netops-api
  namespace: netops
spec:
  podSelector:
    matchLabels:
      app: netops-api
  policyTypes:
    - Ingress
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: monitoring
      ports:
        - protocol: TCP
          port: 8000
```

### Workflow SOPS + age

```bash
mkdir -p ~/.config/sops/age
age-keygen -o ~/.config/sops/age/keys.txt
# Copier la ligne "# public key: age1..." affichée
export AGE_PUB="age1xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

cat <<EOF > secret.yaml
netbox_token: super-secret-lab-token
bgp_md5_password: change-me-in-prod
EOF

sops --age "$AGE_PUB" --encrypt secret.yaml > secret.enc.yaml
rm secret.yaml                    # ne jamais laisser le clair !
cat secret.enc.yaml               # valeurs chiffrées ENC[AES256_GCM,...]
sops --decrypt secret.enc.yaml    # fonctionne uniquement si vous avez keys.txt
```
