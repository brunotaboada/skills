---
name: docker-java
description: >
  Containerizes Java applications with production-grade multi-stage Docker
  builds, security hardening, and cloud deployment optimization. Use when
  user asks to 'dockerize a Java app', 'create a Dockerfile for Spring Boot',
  'containerize my Java application', 'optimize Docker image for Java',
  or 'build a secure container for my microservice'.
metadata:
  author: cloud-native-java-team
  version: "1.0.0"
license: Apache-2.0
allowed-tools: Bash Read Edit
---

# Docker for Java Applications

## Overview

This skill generates optimized, secure Docker configurations for Java
applications. It produces multi-stage Dockerfiles leveraging Spring Boot
layered JARs, runs as non-root, uses distroless or Eclipse Temurin slim
base images, and follows container security best practices.

## Workflow

1. **Assess application** — Determine build tool (Maven/Gradle), Java
   version, framework (Spring Boot, Quarkus, etc.)
2. **Generate Dockerfile** — Use multi-stage build from `assets/Dockerfile.spring-boot`
3. **Create .dockerignore** — Exclude unnecessary files from build context
4. **Configure docker-compose** — For local development with dependencies
5. **Validate** — Run `scripts/validate_dockerfile.sh`
6. **Optimize** — Check image size, layer count, security scan

## Cloud Code Standards

### Multi-Stage Build Pattern

All Java Dockerfiles MUST use multi-stage builds:

```dockerfile
# Stage 1: Build
FROM eclipse-temurin:21-jdk-jammy AS builder
WORKDIR /app
COPY . .
RUN ./mvnw clean package -DskipTests

# Stage 2: Extract layers (Spring Boot)
FROM eclipse-temurin:21-jdk-jammy AS extractor
WORKDIR /app
COPY --from=builder /app/target/*.jar app.jar
RUN java -Djarmode=layertools -jar app.jar extract

# Stage 3: Runtime
FROM eclipse-temurin:21-jre-jammy
# ... (see assets/Dockerfile.spring-boot for complete template)
```

### Security Requirements

| Requirement | Implementation |
|---|---|
| Non-root execution | Create `appuser` (UID 1001), run as that user |
| Read-only filesystem | Use `--read-only` flag in deployment |
| No shell in prod | Use distroless base or remove shell after setup |
| No secrets in image | Use build args or runtime env vars only |
| Minimal base image | `eclipse-temurin:21-jre-jammy` or `gcr.io/distroless/java21-debian12` |
| Scan for CVEs | Run Trivy/Grype before pushing to registry |

### Image Optimization

- **Layer caching**: Copy `pom.xml` and download dependencies BEFORE copying source
- **Layered JARs**: Use Spring Boot layered JAR extraction for optimal Docker layers
- **Layer order** (bottom to top):
  1. `dependencies` (changes rarely)
  2. `spring-boot-loader`
  3. `snapshot-dependencies`
  4. `application` (changes most often)
- **Target image size**: Under 300MB for JRE-based; under 200MB for distroless

### JVM Configuration for Containers

```dockerfile
ENV JAVA_OPTS="-XX:+UseG1GC \
  -XX:MaxRAMPercentage=75.0 \
  -XX:InitialRAMPercentage=50.0 \
  -XX:+UseContainerSupport \
  -Djava.security.egd=file:/dev/./urandom"
```

Key flags:
- `UseContainerSupport` — Respect container memory/CPU limits
- `MaxRAMPercentage=75.0` — Leave headroom for non-heap memory
- `UseG1GC` — Best general-purpose GC for containers

### Health Check

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD curl -f http://localhost:8080/actuator/health/liveness || exit 1
```

### Labels (OCI Standard)

```dockerfile
LABEL org.opencontainers.image.source="https://github.com/org/repo"
LABEL org.opencontainers.image.version="0.1.0"
LABEL org.opencontainers.image.description="Service description"
```

## Quality Standards

- Image size under 300MB (JRE-based)
- Non-root user with UID >= 1000
- No hardcoded secrets or credentials
- HEALTHCHECK instruction present
- .dockerignore excludes .git, target/, *.md, IDE files
- Multi-stage build with at least 2 stages
- OCI labels present

## File References

- Dockerfile template: `assets/Dockerfile.spring-boot`
- Distroless variant: `assets/Dockerfile.distroless`
- Docker Compose: `assets/docker-compose.yml`
- .dockerignore: `assets/.dockerignore`
- Security standards: `references/container-security.md`
- Optimization guide: `references/image-optimization.md`
- Validation script: `scripts/validate_dockerfile.sh`
- Build script: `scripts/build_image.sh`
