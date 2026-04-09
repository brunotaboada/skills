# Sample Kubernetes Deployment

Generated with:
```bash
python scripts/generate_manifests.py \
  --name order-service \
  --image ghcr.io/myorg/order-service \
  --version 0.1.0 \
  --namespace production \
  --size medium \
  --output ./k8s
```

## Generated Files

```
k8s/
├── deployment.yml       # Deployment with probes, resources, security
├── service.yml          # ClusterIP service
├── configmap.yml        # Non-sensitive configuration
├── secret.yml           # Credentials (use external-secrets in prod)
├── hpa.yml              # Horizontal Pod Autoscaler
├── pdb.yml              # Pod Disruption Budget
├── ingress.yml          # Ingress with TLS
└── kustomization.yaml   # Kustomize for easy application
```

## Deploy

```bash
# Validate first
bash scripts/validate_manifests.sh ./k8s

# Apply
kubectl apply -k ./k8s

# Verify
kubectl -n production get pods -l app.kubernetes.io/name=order-service
kubectl -n production rollout status deployment/order-service

# Check health
kubectl -n production port-forward svc/order-service 8080:80
curl http://localhost:8080/actuator/health
```

## Validation Output

```
=== Kubernetes Manifest Validation ===
[PASS]  deployment.yml present
[PASS]  service.yml present
[PASS]  configmap.yml present
[PASS]  hpa.yml present
[PASS]  pdb.yml present
[PASS]  Resource limits defined
[PASS]  Liveness probe configured
[PASS]  Readiness probe configured
[PASS]  Startup probe configured (important for JVM)
[PASS]  runAsNonRoot enabled
[PASS]  Read-only root filesystem
[PASS]  Standard Kubernetes labels present
=== Results ===
Errors:   0
Warnings: 0
PASSED
```
