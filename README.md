# ☁️ Cloud-Native Java Development Skills

A comprehensive collection of AI agent skills for building production-ready, cloud-native Java applications. These skills provide structured guidance, templates, scripts, and best practices for modern Java microservice development.

## 📦 Skills Overview

| # | Skill | Description |
|---|-------|-------------|
| 1 | [spring-boot-microservice](./spring-boot-microservice/) | Generate production-ready Spring Boot microservices with 12-factor compliance, health checks, structured logging, and Prometheus metrics |
| 2 | [docker-java](./docker-java/) | Containerize Java applications with multi-stage builds, layered JARs, non-root execution, and distroless images |
| 3 | [kubernetes-java](./kubernetes-java/) | Deploy Java apps to Kubernetes with JVM-tuned probes, resource sizing, HPA, PDB, and security contexts |
| 4 | [rest-api-spring](./rest-api-spring/) | Build enterprise REST APIs with validation, RFC 7807 error handling, OpenAPI docs, pagination, and versioning |
| 5 | [spring-cloud-patterns](./spring-cloud-patterns/) | Implement distributed patterns — Config Server, Eureka, Circuit Breaker (Resilience4j), and API Gateway |

## 🏗️ Skill Structure

Each skill follows a consistent structure:

```
skill-name/
├── SKILL.md              # Main skill definition (metadata + workflow + standards)
├── scripts/              # Automation scripts (generators, validators)
├── references/           # In-depth technical references and guides
├── assets/               # Templates, config files, and boilerplate
└── examples/             # Sample outputs demonstrating expected results
```

## 🚀 Quick Start

### Phase 1: Core Microservice
Use **spring-boot-microservice** to scaffold a new service:
```bash
python3 spring-boot-microservice/scripts/generate_project.py \
  --name order-service --group com.example --java-version 21
```

### Phase 2: Containerization
Use **docker-java** to containerize your service:
```bash
# Validate your Dockerfile
bash docker-java/scripts/validate_dockerfile.sh Dockerfile
```

### Phase 3: Kubernetes Deployment
Use **kubernetes-java** to generate K8s manifests:
```bash
python3 kubernetes-java/scripts/generate_manifests.py \
  --service order-service --image registry.example.com/order-service \
  --version 1.0.0 --namespace production --profile medium
```

### Phase 4: REST API Design
Use **rest-api-spring** to scaffold CRUD endpoints:
```bash
python3 rest-api-spring/scripts/generate_crud.py \
  --entity Order --package com.example.orderservice
```

### Phase 5: Distributed Patterns
Use **spring-cloud-patterns** to add cloud infrastructure:
```bash
python3 spring-cloud-patterns/scripts/generate_cloud_config.py \
  --service order-service --patterns config,eureka,circuitbreaker
```

## 🎯 Key Features

- **Production-Ready**: Every template follows industry best practices for security, observability, and resilience
- **12-Factor Compliant**: Externalized configuration, stateless processes, structured logging
- **Security-First**: Non-root containers, read-only filesystems, no secrets in code
- **Observable**: Prometheus metrics, structured JSON logging, health probes
- **Automated Validation**: Each skill includes validation scripts to verify compliance

## 📋 Technology Stack

- **Java 21** with Spring Boot 3.2.x
- **Spring Cloud 2023.0.x** (Config, Eureka, Gateway, Resilience4j)
- **Docker** with multi-stage builds and distroless images
- **Kubernetes** with HPA, PDB, and Pod Security Standards
- **OpenAPI 3.0** with SpringDoc
- **Micrometer + Prometheus** for metrics
- **Logback** with structured JSON logging

## 📄 License

This project is provided as-is for educational and development purposes.
