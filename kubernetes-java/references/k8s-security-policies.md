# Kubernetes Security Policies for Java Workloads

## Pod Security Standards

### Restricted Profile (Recommended for Production)

Apply the `restricted` Pod Security Standard:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: my-namespace
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
```

### Required Security Context

```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 1001
  runAsGroup: 1001
  fsGroup: 1001
  readOnlyRootFilesystem: true
  allowPrivilegeEscalation: false
  capabilities:
    drop: ["ALL"]
  seccompProfile:
    type: RuntimeDefault
```

## Network Policies

### Default Deny All

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
spec:
  podSelector: {}
  policyTypes:
    - Ingress
    - Egress
```

### Allow Specific Traffic

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-my-service
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/name: my-service
  policyTypes:
    - Ingress
    - Egress
  ingress:
    - from:
        - podSelector:
            matchLabels:
              app.kubernetes.io/name: api-gateway
      ports:
        - port: 8080
  egress:
    - to:
        - podSelector:
            matchLabels:
              app.kubernetes.io/name: postgres
      ports:
        - port: 5432
    - to:  # DNS
        - namespaceSelector: {}
      ports:
        - port: 53
          protocol: UDP
```

## RBAC

### Service Account per Microservice

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: my-service
  annotations:
    # For AWS IRSA / GCP Workload Identity
    eks.amazonaws.com/role-arn: arn:aws:iam::123456789:role/my-service
automountServiceAccountToken: false
```

## Secrets Management

### Best Practices

1. **Never store secrets in Git** — Use sealed-secrets or external-secrets-operator
2. **External secrets stores**: HashiCorp Vault, AWS Secrets Manager, GCP Secret Manager
3. **Rotate secrets** without pod restarts using Reloader or stakater/Reloader
4. **Encrypt etcd** at rest for Kubernetes secrets
