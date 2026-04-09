# Container Security Standards for Java Applications

## Table of Contents
1. [Image Security](#image-security)
2. [Build Security](#build-security)
3. [Runtime Security](#runtime-security)
4. [Registry Security](#registry-security)
5. [Scanning and Compliance](#scanning-and-compliance)

---

## Image Security

### Base Image Selection

| Base Image | Size | Security | Use Case |
|---|---|---|---|
| `eclipse-temurin:21-jre-jammy` | ~220MB | Good | General production |
| `gcr.io/distroless/java21-debian12` | ~130MB | Best | High-security environments |
| `amazoncorretto:21-alpine` | ~190MB | Good | AWS-optimized |
| `eclipse-temurin:21-jre-alpine` | ~170MB | Good | Size-optimized |

**Rules:**
- ALWAYS pin to a specific version tag (not `latest`)
- Prefer `-jammy` or `-alpine` variants over full OS images
- Rebuild images weekly to pick up base image security patches
- Verify image signatures when available

### Non-Root Execution

```dockerfile
# Create dedicated user and group
RUN groupadd --gid 1001 appgroup && \
    useradd --uid 1001 --gid appgroup --shell /bin/false --create-home appuser

# Set ownership
COPY --chown=appuser:appgroup --from=builder /app/target/*.jar app.jar

# Switch to non-root
USER appuser:appgroup
```

**Never:**
- Run as UID 0 (root)
- Use `USER nobody` (UID varies across distros)
- Install `sudo` or `su` in the image

---

## Build Security

### Secret Handling

**NEVER** do this:
```dockerfile
# BAD: Secret baked into image layer
COPY .env /app/.env
ENV DB_PASSWORD=mysecret
```

**DO** this:
```dockerfile
# GOOD: Secret injected at runtime
ENV DB_PASSWORD=""
# Or use Docker secrets / Kubernetes secrets
```

For build-time secrets (e.g., private Maven repos):
```dockerfile
RUN --mount=type=secret,id=maven_settings,dst=/root/.m2/settings.xml \
    ./mvnw clean package -B
```

### Dependency Verification

- Enable Maven dependency verification: `mvn verify`
- Use `dependencyCheck` plugin for known CVEs
- Lock dependency versions (no `LATEST` or version ranges)

---

## Runtime Security

### Read-Only Filesystem

```yaml
# docker-compose.yml or K8s pod spec
securityContext:
  readOnlyRootFilesystem: true
```

Allow tmp directory:
```yaml
volumeMounts:
  - name: tmp
    mountPath: /tmp
volumes:
  - name: tmp
    emptyDir:
      sizeLimit: 100Mi
```

### Resource Limits

Always set memory and CPU limits:
```yaml
resources:
  limits:
    memory: 512Mi
    cpu: "1"
  requests:
    memory: 256Mi
    cpu: "0.25"
```

### Network Policies

- Restrict egress to only required services
- Use network policies in Kubernetes
- Disable inter-container communication unless needed

---

## Registry Security

- Use private container registries (ECR, GCR, ACR, GHCR)
- Enable vulnerability scanning on push
- Sign images with Cosign or Notary
- Implement image pull policies: `Always` for production tags
- Never use `:latest` tag in production deployments

---

## Scanning and Compliance

### Required Scans

| Scanner | Purpose | When |
|---|---|---|
| Trivy | CVE scanning | CI/CD pipeline, pre-push |
| Hadolint | Dockerfile linting | Pre-commit, CI |
| Grype | Vulnerability DB | CI/CD pipeline |
| Dockle | CIS benchmark | Pre-deployment |

### Compliance Checklist

- [ ] No HIGH or CRITICAL CVEs in production images
- [ ] Non-root user configured
- [ ] No secrets in image layers
- [ ] Base image pinned to specific version
- [ ] HEALTHCHECK defined
- [ ] OCI labels present
- [ ] .dockerignore excludes sensitive files
- [ ] Image signed before deployment
