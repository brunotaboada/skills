# Sample Spring Cloud Architecture

Generated with the `spring-cloud-patterns` skill.

## Architecture Overview

```
                        ┌────────────────┐
     Clients ───────>  │  API Gateway   │
                        │  (port 8080)   │
                        └────┬───┬──────┘
                             │   │
              ┌───────────┘   └───────────┐
              │                             │
     ┌───────┴────────┐       ┌────────┴───────┐
     │ Order Service   │       │ Product Service │
     │ (x2 instances)  │──CB──>│                 │
     └───────┬────────┘       └────────────────┘
              │
     ┌───────┴────────┐
     │  PostgreSQL     │
     └────────────────┘

     Infrastructure:
     ┌────────────────┐  ┌────────────────┐
     │ Config Server   │  │ Eureka Server   │
     │ (port 8888)     │  │ (port 8761)     │
     └────────────────┘  └────────────────┘
     CB = Circuit Breaker
```

## Patterns Applied

| Pattern | Component | Purpose |
|---|---|---|
| Config Server | config-server:8888 | Centralized configuration from Git |
| Service Discovery | eureka-server:8761 | Dynamic service registration |
| API Gateway | api-gateway:8080 | Single entry point, routing, rate limiting |
| Circuit Breaker | order-service | Resilience for product-service calls |
| Load Balancing | api-gateway, order-service | Client-side via Spring Cloud LoadBalancer |

## Quick Start

```bash
# Start the full stack
docker compose up -d

# Wait for services to register
sleep 30

# Check Eureka dashboard
open http://localhost:8761

# Test via gateway
curl http://localhost:8080/api/v1/orders

# Check circuit breaker state
curl http://localhost:8080/actuator/circuitbreakers

# Monitor gateway routes
curl http://localhost:8080/actuator/gateway/routes
```

## Config Generation

```bash
# Generate config for a new service
python scripts/generate_cloud_config.py \
  --name payment-service \
  --patterns config,eureka,circuitbreaker \
  --output ./payment-service/src/main/resources
```
