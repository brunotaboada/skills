# Spring Cloud Config Server Guide

## Table of Contents
1. [Architecture](#architecture)
2. [Server Setup](#server-setup)
3. [Client Configuration](#client-configuration)
4. [Encryption](#encryption)
5. [Configuration Refresh](#configuration-refresh)
6. [Production Best Practices](#production-best-practices)

---

## Architecture

```
                    ┌─────────────────┐
                    │   Git Repository  │
                    │  (config files)   │
                    └────────┬────────┘
                             │
                    ┌────────┴────────┐
                    │  Config Server    │
                    │  (port 8888)      │
                    └────┬──────┬─────┘
                         │      │
              ┌─────────┴┐  ┌──┴─────────┐
              │ Service A  │  │ Service B  │
              └──────────┘  └──────────┘
```

Config file naming in Git repo:
```
order-service.yml           # Default profile
order-service-dev.yml       # Dev profile
order-service-prod.yml      # Prod profile
application.yml             # Shared across all services
```

## Server Setup

### Dependencies

```xml
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-config-server</artifactId>
</dependency>
```

### Main Class

```java
@SpringBootApplication
@EnableConfigServer
public class ConfigServerApplication {
    public static void main(String[] args) {
        SpringApplication.run(ConfigServerApplication.class, args);
    }
}
```

## Client Configuration

### Spring Boot 3.x (import-based)

```yaml
spring:
  config:
    import: optional:configserver:http://localhost:8888
  cloud:
    config:
      fail-fast: true
      retry:
        initial-interval: 1000
        max-attempts: 6
```

The `optional:` prefix prevents startup failure if the config server is down.
Remove it in production for `fail-fast` behavior.

## Encryption

### Symmetric Encryption

```bash
# Encrypt a value
curl -X POST http://localhost:8888/encrypt -d 'my-secret-password'
# Returns: AQA...(cipher text)

# Use in config file
spring:
  datasource:
    password: '{cipher}AQA...'
```

### Asymmetric (RSA) Encryption

```yaml
# Config server application.yml
encrypt:
  key-store:
    location: classpath:keystore.jks
    password: ${KEYSTORE_PASSWORD}
    alias: config-key
```

## Configuration Refresh

### Manual Refresh

```bash
curl -X POST http://service:8080/actuator/refresh
```

Beans annotated with `@RefreshScope` will be recreated.

### Spring Cloud Bus (Automatic)

Add `spring-cloud-starter-bus-amqp` or `spring-cloud-starter-bus-kafka`.
A single POST to `/actuator/busrefresh` propagates to all instances.

## Production Best Practices

1. **High availability**: Run 2+ config server instances behind a load balancer
2. **Security**: Enable authentication (Basic or OAuth2)
3. **Encryption**: Always encrypt sensitive values
4. **Git backend**: Use SSH keys for private repos
5. **Caching**: Config server caches by default; clients should cache locally
6. **Monitoring**: Alert on config server health failures
7. **Fallback**: Clients should have sensible defaults for offline startup
