---
name: spring-boot-microservice
description: >
  Generates production-ready Spring Boot microservices following cloud-native
  and 12-factor app principles. Use when user asks to 'create a microservice',
  'scaffold a Spring Boot service', 'set up a cloud-native Java app',
  'generate a 12-factor Spring Boot project', or 'create a production-ready
  Spring Boot application with health checks and graceful shutdown'.
metadata:
  author: cloud-native-java-team
  version: "1.0.0"
license: Apache-2.0
allowed-tools: Bash Read Edit
---

# Spring Boot Microservice Generator

## Overview

This skill scaffolds enterprise-grade Spring Boot microservices that are
cloud-native by default. Every generated service adheres to the 12-factor
app methodology, includes health/readiness probes, externalized configuration,
structured logging, graceful shutdown, and is ready for containerized deployment.

## Workflow

1. **Gather requirements** — Determine service name, Java version (17/21),
   Spring Boot version (3.2+), dependencies (web, data-jpa, actuator, etc.)
2. **Generate project** — Run `scripts/generate_project.py` or use the
   pom.xml template from `assets/pom-template.xml`
3. **Apply 12-factor configuration** — Externalize all config via
   `application.yml` with environment variable placeholders
4. **Wire health checks** — Actuator endpoints: `/actuator/health/liveness`,
   `/actuator/health/readiness`
5. **Configure graceful shutdown** — Set `server.shutdown=graceful` with
   lifecycle timeout
6. **Add structured logging** — JSON-formatted logs via Logback config
   from `assets/logback-spring.xml`
7. **Validate** — Run `scripts/validate_project.sh` to verify structure

## Cloud Code Standards

### 12-Factor Compliance

| Factor | Implementation |
|---|---|
| I. Codebase | One repo per service; tracked in Git |
| II. Dependencies | Explicit in `pom.xml`; no system-level deps |
| III. Config | `application.yml` with `${ENV_VAR:default}` pattern |
| IV. Backing services | Datasources/queues injected via config |
| V. Build/release/run | Maven profiles: `dev`, `staging`, `prod` |
| VI. Processes | Stateless; session in external store (Redis) |
| VII. Port binding | Embedded Tomcat; `server.port=${PORT:8080}` |
| VIII. Concurrency | Scale via container orchestration |
| IX. Disposability | Graceful shutdown; fast startup |
| X. Dev/prod parity | Same Docker image across environments |
| XI. Logs | Stdout/stderr JSON via Logback |
| XII. Admin processes | Spring Boot CLI or one-off containers |

### Required Dependencies

```xml
spring-boot-starter-web
spring-boot-starter-actuator
spring-boot-starter-validation
micrometer-registry-prometheus
logback-classic (with JSON encoder)
```

### Health Check Configuration

```yaml
management:
  endpoints:
    web:
      exposure:
        include: health,info,prometheus,metrics
  endpoint:
    health:
      show-details: when_authorized
      probes:
        enabled: true
  health:
    livenessState:
      enabled: true
    readinessState:
      enabled: true
```

### Graceful Shutdown

```yaml
server:
  shutdown: graceful
spring:
  lifecycle:
    timeout-per-shutdown-phase: 30s
```

### Layered Architecture

```
src/main/java/com/example/{service}/
├── Application.java            # @SpringBootApplication
├── config/                     # @Configuration classes
├── controller/                 # @RestController (thin)
├── service/                    # Business logic
├── repository/                 # Data access
├── model/
│   ├── entity/                 # JPA entities
│   └── dto/                    # Request/Response DTOs
├── exception/                  # Global exception handler
└── util/                       # Helpers
```

## Quality Standards

- All services must start in under 10 seconds
- Zero compiler warnings
- Actuator health endpoint must return HTTP 200 on healthy startup
- All configuration externalized — no hardcoded URLs, ports, or credentials
- Structured JSON logging enabled by default
- Test coverage target: 80%+ with JUnit 5 and Mockito

## File References

- Cloud code standards: `references/cloud-native-standards.md`
- 12-factor deep dive: `references/twelve-factor-checklist.md`
- POM template: `assets/pom-template.xml`
- Application config: `assets/application.yml`
- Logback config: `assets/logback-spring.xml`
- Project generator: `scripts/generate_project.py`
- Validation script: `scripts/validate_project.sh`
- Example output: `examples/sample-service/`
