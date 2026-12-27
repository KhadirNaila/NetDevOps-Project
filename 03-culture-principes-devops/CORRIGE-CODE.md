# Phase 03 — Culture & principes fondamentaux DevOps (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Code du corrigé

### Impératif (comment)

```text
# Risque : si déjà présent ou ordre incorrect,
# erreurs ou lignes dupliquées !
conf t
interface lo
 ip address 10.0.0.1/32
exit
router bgp 65001
 neighbor 10.0.0.2 remote-as 65001
exit
end
write memory
```

### Déclaratif (quoi)

```yaml
# L'outil calcule lui-même le diff
# et n'applique que l'écart nécessaire.
hostname: R1
loopback: 10.0.0.1/32
bgp:
  asn: 65001
  neighbors:
    - ip: 10.0.0.2
      remote_as: 65001
      state: present
```

### Comparaison rapide Linux

```bash
# NON idempotent : à chaque exécution, la ligne est dupliquée !
echo "10.0.0.1 R1" >> /etc/hosts

# Idempotent : vérifie d'abord l'absence avant d'ajouter
grep -qxF "10.0.0.1 R1" /etc/hosts || echo "10.0.0.1 R1" >> /etc/hosts
```
