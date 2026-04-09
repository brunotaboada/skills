# Docker Image Optimization for Java

## Table of Contents
1. [Layer Caching Strategy](#layer-caching-strategy)
2. [Spring Boot Layered JARs](#spring-boot-layered-jars)
3. [Size Reduction Techniques](#size-reduction-techniques)
4. [Build Performance](#build-performance)

---

## Layer Caching Strategy

### Optimal COPY Order

Docker caches layers from top to bottom. Order files by change frequency:

```dockerfile
# 1. Build tool wrapper (rarely changes)
COPY mvnw ./
COPY .mvn .mvn

# 2. Dependency descriptor (changes with dep updates)
COPY pom.xml ./

# 3. Download dependencies (cached until pom.xml changes)
RUN ./mvnw dependency:resolve -B

# 4. Source code (changes frequently)
COPY src ./src

# 5. Build (re-runs only when source changes)
RUN ./mvnw clean package -DskipTests -B
```

### Cache Mounts (BuildKit)

```dockerfile
RUN --mount=type=cache,target=/root/.m2/repository \
    ./mvnw clean package -DskipTests -B
```

This persists the Maven local repository across builds.

---

## Spring Boot Layered JARs

### Enable in pom.xml

```xml
<plugin>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-maven-plugin</artifactId>
    <configuration>
        <layers><enabled>true</enabled></layers>
    </configuration>
</plugin>
```

### Extract and Copy Layers

```dockerfile
# Extract
RUN java -Djarmode=layertools -jar app.jar extract

# Copy in order (least changing first)
COPY --from=extractor /extract/dependencies/ ./
COPY --from=extractor /extract/spring-boot-loader/ ./
COPY --from=extractor /extract/snapshot-dependencies/ ./
COPY --from=extractor /extract/application/ ./
```

Benefit: When only application code changes, Docker rebuilds only the
last layer instead of the entire fat JAR.

---

## Size Reduction Techniques

| Technique | Savings | Implementation |
|---|---|---|
| JRE instead of JDK | ~200MB | Use `*-jre-*` base image |
| Alpine-based image | ~50MB | Use `*-alpine` variant |
| Distroless | ~100MB | `gcr.io/distroless/java21-debian12` |
| Remove build tools | ~150MB | Multi-stage build |
| jlink custom JRE | ~100MB | Custom runtime image |
| Clean package cache | ~20MB | `rm -rf /var/cache/apt/*` |

### Custom JRE with jlink

```dockerfile
FROM eclipse-temurin:21-jdk-jammy AS jre-builder
RUN jlink \
    --add-modules java.base,java.logging,java.sql,java.naming,java.management,java.instrument,java.desktop,java.security.jgss \
    --strip-debug --no-man-pages --no-header-files \
    --compress=2 --output /custom-jre

FROM debian:bookworm-slim
COPY --from=jre-builder /custom-jre /opt/java
ENV PATH="/opt/java/bin:$PATH"
```

---

## Build Performance

### BuildKit

Always enable BuildKit:
```bash
export DOCKER_BUILDKIT=1
# or
docker buildx build ...
```

### Parallel Builds

```bash
docker buildx build --platform linux/amd64,linux/arm64 -t myimage:latest .
```

### CI/CD Caching

```yaml
# GitHub Actions example
- uses: docker/build-push-action@v5
  with:
    cache-from: type=gha
    cache-to: type=gha,mode=max
```
