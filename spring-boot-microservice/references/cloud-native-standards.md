# Cloud-Native Java Standards

## Table of Contents
1. [Configuration Management](#configuration-management)
2. [Observability](#observability)
3. [Resilience](#resilience)
4. [Security Defaults](#security-defaults)
5. [Performance](#performance)

---

## Configuration Management

### Environment Variable Pattern
All configuration values that change between environments MUST use the
`${ENV_VAR:default}` placeholder pattern in `application.yml`:

```yaml
spring:
  datasource:
    url: ${DB_URL:jdbc:postgresql://localhost:5432/mydb}
    username: ${DB_USERNAME:dev}
    password: ${DB_PASSWORD:dev}
```

### Configuration Hierarchy
1. Environment variables (highest priority)
2. Command-line arguments
3. `application-{profile}.yml`
4. `application.yml` (lowest priority)

### Secrets Management
- NEVER commit secrets to source control
- Use Kubernetes Secrets or external vault (HashiCorp Vault, AWS Secrets Manager)
- Mount secrets as environment variables, not files when possible
- Rotate secrets regularly; design for zero-downtime rotation

---

## Observability

### Three Pillars

#### 1. Logging
- Use structured JSON logging in production (Logstash encoder)
- Include correlation IDs: `traceId`, `spanId`
- Log levels: ERROR (alerts), WARN (investigate), INFO (business events), DEBUG (dev only)
- NEVER log PII, credentials, or full request/response bodies in production

#### 2. Metrics
- Expose Prometheus metrics via Micrometer (`/actuator/prometheus`)
- Required metrics:
  - `http_server_requests` (latency, status codes)
  - `jvm_memory_used`, `jvm_gc_pause`
  - Custom business metrics (orders_created, payments_processed)
- Use `@Timed` annotation for method-level timing

#### 3. Tracing
- Integrate Micrometer Tracing (formerly Spring Cloud Sleuth)
- Propagate W3C trace context headers
- Export spans to Jaeger or Zipkin

### Health Checks
- `/actuator/health/liveness` — Is the process alive? (restart if false)
- `/actuator/health/readiness` — Can it accept traffic? (remove from LB if false)
- Custom health indicators for critical dependencies

---

## Resilience

### Patterns
- **Circuit Breaker**: Resilience4j with fallback methods
- **Retry**: Exponential backoff with jitter; max 3 retries
- **Timeout**: HTTP client timeouts: connect=5s, read=10s
- **Bulkhead**: Limit concurrent calls to external services

### Graceful Shutdown
```yaml
server:
  shutdown: graceful
spring:
  lifecycle:
    timeout-per-shutdown-phase: 30s
```
Process:
1. Stop accepting new requests
2. Complete in-flight requests (up to timeout)
3. Close database connections
4. Shut down

---

## Security Defaults

- Run as non-root user in containers
- Disable actuator endpoints in production except: health, info, prometheus
- Use Spring Security for authentication/authorization
- Enable CORS only for known origins
- Set security headers: `X-Content-Type-Options`, `X-Frame-Options`, `Strict-Transport-Security`
- Validate all input with Bean Validation (`@Valid`)

---

## Performance

- Use virtual threads (Java 21+) for I/O-bound services
- Enable GraalVM native image for fast-startup requirements
- Connection pooling: HikariCP (default) with proper sizing
  - `maximum-pool-size`: 2 * CPU cores + effective_spindle_count
- Enable Spring Boot layered JARs for Docker layer caching
- Use JVM flags: `-XX:+UseG1GC -XX:MaxRAMPercentage=75.0`
