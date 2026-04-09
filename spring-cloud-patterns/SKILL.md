---
name: spring-cloud-patterns
description: >
  Implements cloud-native patterns using Spring Cloud including Config Server,
  Service Discovery with Eureka, Circuit Breaker with Resilience4j, and API
  Gateway. Use when user asks to 'set up Spring Cloud Config', 'implement
  service discovery', 'add circuit breaker', 'configure API gateway',
  'implement Eureka', 'add Resilience4j', 'set up centralized configuration',
  or 'create a microservice architecture with Spring Cloud'.
metadata:
  author: cloud-native-java-team
  version: "1.0.0"
license: Apache-2.0
allowed-tools: Bash Read Edit
---

# Spring Cloud Patterns

## Overview

This skill implements the core cloud-native patterns for distributed Java
microservice architectures using Spring Cloud 2023.x (compatible with
Spring Boot 3.2+). It covers centralized configuration, service discovery,
circuit breaking, and API gateway routing.

## Workflow

1. **Assess architecture** — Determine which patterns are needed based on
   the number of services, deployment model, and reliability requirements
2. **Select patterns** — Use decision matrix below
3. **Generate configurations** — Run `scripts/generate_cloud_config.py`
4. **Configure dependencies** — Add Spring Cloud BOM and starters
5. **Implement patterns** — Follow pattern-specific guides in `references/`
6. **Test** — Verify with local Docker Compose setup from `assets/`
7. **Validate** — Run `scripts/validate_cloud_setup.sh`

## Pattern Decision Matrix

| Pattern | When to Use | Spring Cloud Component |
|---|---|---|
| Centralized Config | 3+ services sharing config | Spring Cloud Config Server |
| Service Discovery | Dynamic service-to-service calls | Eureka (self-hosted) or K8s-native |
| Circuit Breaker | External/unreliable service calls | Resilience4j |
| API Gateway | Single entry point for clients | Spring Cloud Gateway |
| Load Balancing | Multiple service instances | Spring Cloud LoadBalancer |
| Distributed Tracing | Request flow visibility | Micrometer Tracing |

## Cloud Code Standards

### Spring Cloud BOM

```xml
<dependencyManagement>
    <dependencies>
        <dependency>
            <groupId>org.springframework.cloud</groupId>
            <artifactId>spring-cloud-dependencies</artifactId>
            <version>2023.0.1</version>
            <type>pom</type>
            <scope>import</scope>
        </dependency>
    </dependencies>
</dependencyManagement>
```

### Pattern 1: Config Server

**Server** (dedicated microservice):
```yaml
spring:
  cloud:
    config:
      server:
        git:
          uri: ${CONFIG_REPO_URI}
          default-label: main
          clone-on-start: true
        encrypt:
          enabled: true
server:
  port: 8888
```

**Client** (every microservice):
```yaml
spring:
  config:
    import: optional:configserver:http://${CONFIG_SERVER:localhost}:8888
  cloud:
    config:
      fail-fast: true
      retry:
        initial-interval: 1000
        max-attempts: 6
```

Rules:
- Encrypt sensitive values with `/encrypt` endpoint
- Use Git backend for versioned config
- Enable `fail-fast` with retry in production
- Support config refresh via Spring Cloud Bus or `/actuator/refresh`

### Pattern 2: Service Discovery (Eureka)

**Server**:
```yaml
eureka:
  client:
    register-with-eureka: false
    fetch-registry: false
  server:
    enable-self-preservation: true
    renewal-percent-threshold: 0.85
server:
  port: 8761
```

**Client**:
```yaml
eureka:
  client:
    service-url:
      defaultZone: http://${EUREKA_HOST:localhost}:8761/eureka/
    registry-fetch-interval-seconds: 15
  instance:
    prefer-ip-address: true
    lease-renewal-interval-in-seconds: 15
    lease-expiration-duration-in-seconds: 45
    metadata-map:
      version: ${APP_VERSION:unknown}
```

Rules:
- Use `prefer-ip-address: true` in containerized environments
- Set `lease-renewal-interval` < `lease-expiration-duration`
- In Kubernetes, consider using native service discovery instead

### Pattern 3: Circuit Breaker (Resilience4j)

```yaml
resilience4j:
  circuitbreaker:
    configs:
      default:
        sliding-window-type: COUNT_BASED
        sliding-window-size: 10
        minimum-number-of-calls: 5
        failure-rate-threshold: 50
        wait-duration-in-open-state: 10s
        permitted-number-of-calls-in-half-open-state: 3
        automatic-transition-from-open-to-half-open-enabled: true
    instances:
      payment-service:
        base-config: default
  retry:
    configs:
      default:
        max-attempts: 3
        wait-duration: 1s
        exponential-backoff-multiplier: 2
        retry-exceptions:
          - java.io.IOException
          - java.net.SocketTimeoutException
  timelimiter:
    configs:
      default:
        timeout-duration: 5s
```

```java
@Service
public class PaymentClient {

    @CircuitBreaker(name = "payment-service", fallbackMethod = "paymentFallback")
    @Retry(name = "default")
    @TimeLimiter(name = "default")
    public CompletableFuture<PaymentResponse> processPayment(PaymentRequest req) {
        return CompletableFuture.supplyAsync(() -> restClient.post(...));
    }

    private CompletableFuture<PaymentResponse> paymentFallback(
            PaymentRequest req, Throwable ex) {
        log.warn("Payment service unavailable, using fallback", ex);
        return CompletableFuture.completedFuture(
            PaymentResponse.pending(req.getOrderId()));
    }
}
```

Rules:
- Always define a fallback method
- Order: `@Retry` > `@CircuitBreaker` > `@TimeLimiter`
- Monitor circuit state via `/actuator/circuitbreakers`
- Log fallback invocations with WARN level

### Pattern 4: API Gateway

```yaml
spring:
  cloud:
    gateway:
      routes:
        - id: order-service
          uri: lb://order-service
          predicates:
            - Path=/api/v1/orders/**
          filters:
            - StripPrefix=0
            - name: CircuitBreaker
              args:
                name: order-service
                fallbackUri: forward:/fallback/orders
            - name: RequestRateLimiter
              args:
                redis-rate-limiter:
                  replenishRate: 100
                  burstCapacity: 200
      default-filters:
        - name: Retry
          args:
            retries: 3
            statuses: BAD_GATEWAY,SERVICE_UNAVAILABLE
            backoff:
              firstBackoff: 100ms
              maxBackoff: 500ms
              factor: 2
```

Rules:
- Use `lb://` prefix for load-balanced routing
- Configure circuit breaker per route
- Add rate limiting for public-facing APIs
- Enable CORS at gateway level
- Use gateway for cross-cutting concerns: auth, logging, rate limits

## Quality Standards

- All inter-service calls must have circuit breaker protection
- Config Server must encrypt sensitive values
- Service discovery health checks configured
- API Gateway has rate limiting and circuit breakers per route
- Fallback methods return meaningful degraded responses
- All patterns have Actuator endpoints for monitoring

## File References

- Config Server guide: `references/config-server-guide.md`
- Resilience patterns: `references/resilience-patterns.md`
- Config Server app.yml: `assets/config-server-application.yml`
- Gateway app.yml: `assets/gateway-application.yml`
- Docker Compose (full stack): `assets/docker-compose.yml`
- Cloud BOM pom.xml: `assets/cloud-bom-pom.xml`
- Generator: `scripts/generate_cloud_config.py`
- Validator: `scripts/validate_cloud_setup.sh`
