---
name: kubernetes-java
description: >
  Deploys Java applications to Kubernetes with production-grade manifests,
  health probes, resource limits, ConfigMaps, Secrets, and horizontal
  autoscaling. Use when user asks to 'deploy Java to Kubernetes',
  'create K8s manifests for Spring Boot', 'set up Kubernetes deployment
  for a microservice', 'configure HPA for Java', or 'create Kubernetes
  YAML for my Java application'.
metadata:
  author: cloud-native-java-team
  version: "1.0.0"
license: Apache-2.0
allowed-tools: Bash Read Edit
---

# Kubernetes Deployment for Java Applications

## Overview

This skill generates production-ready Kubernetes manifests for Java
applications. It covers Deployments, Services, ConfigMaps, Secrets,
HPA, PDB, Ingress, and NetworkPolicy — all tuned for JVM workloads
with proper resource sizing, probe configuration, and security contexts.

## Workflow

1. **Assess application** — Determine service name, container image,
   port, resource requirements, dependencies
2. **Generate base manifests** — Run `scripts/generate_manifests.py`
3. **Configure probes** — Liveness, readiness, and startup probes
   tuned for JVM startup time
4. **Set resource limits** — Follow JVM-aware sizing from
   `references/resource-sizing.md`
5. **Externalize config** — ConfigMaps for non-sensitive config,
   Secrets for credentials
6. **Add autoscaling** — HPA with CPU/memory targets
7. **Validate** — Run `scripts/validate_manifests.sh`

## Cloud Code Standards

### Probe Configuration for JVM

Java applications need longer startup times. Always configure:

```yaml
startupProbe:
  httpGet:
    path: /actuator/health/liveness
    port: 8080
  initialDelaySeconds: 10
  periodSeconds: 5
  failureThreshold: 30    # Allow up to 150s for startup
livenessProbe:
  httpGet:
    path: /actuator/health/liveness
    port: 8080
  periodSeconds: 15
  failureThreshold: 3
readinessProbe:
  httpGet:
    path: /actuator/health/readiness
    port: 8080
  periodSeconds: 10
  failureThreshold: 3
```

Key: Use `startupProbe` to prevent liveness kills during JVM warmup.

### Resource Sizing for JVM

| Service Size | CPU Request | CPU Limit | Memory Request | Memory Limit |
|---|---|---|---|---|
| Small (light API) | 250m | 1000m | 256Mi | 512Mi |
| Medium (standard) | 500m | 2000m | 512Mi | 1Gi |
| Large (data-heavy) | 1000m | 4000m | 1Gi | 2Gi |

Rules:
- Memory limit = JVM heap (75% of limit) + non-heap + overhead
- Set `requests` to steady-state usage, `limits` to burst capacity
- ALWAYS set both requests and limits

### Security Context

```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 1001
  runAsGroup: 1001
  readOnlyRootFilesystem: true
  allowPrivilegeEscalation: false
  capabilities:
    drop: ["ALL"]
  seccompProfile:
    type: RuntimeDefault
```

### Graceful Shutdown

```yaml
spec:
  terminationGracePeriodSeconds: 60
  containers:
    - lifecycle:
        preStop:
          exec:
            command: ["sh", "-c", "sleep 5"]
```

The `sleep 5` pre-stop hook allows Kubernetes to remove the pod
from Service endpoints before the app starts shutting down.

### ConfigMap and Secret Patterns

```yaml
# ConfigMap for non-sensitive config
apiVersion: v1
kind: ConfigMap
metadata:
  name: my-service-config
data:
  SPRING_PROFILES_ACTIVE: "prod"
  SERVER_PORT: "8080"
  LOG_LEVEL: "INFO"
---
# Secret for credentials (base64 encoded)
apiVersion: v1
kind: Secret
metadata:
  name: my-service-secrets
type: Opaque
data:
  DB_PASSWORD: <base64-encoded>
```

Mount as environment variables with `envFrom`.

### Horizontal Pod Autoscaler

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: my-service-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: my-service
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

## Quality Standards

- All pods run as non-root with read-only filesystem
- Resource requests and limits set on every container
- Startup, liveness, and readiness probes configured
- PodDisruptionBudget defined (minAvailable >= 1)
- Labels: `app.kubernetes.io/name`, `app.kubernetes.io/version`
- Namespace-scoped (never deploy to `default` namespace)

## File References

- K8s manifest templates: `assets/`
- Resource sizing guide: `references/resource-sizing.md`
- Security policies: `references/k8s-security-policies.md`
- Generator script: `scripts/generate_manifests.py`
- Validation script: `scripts/validate_manifests.sh`
- Example output: `examples/sample-deployment/`
