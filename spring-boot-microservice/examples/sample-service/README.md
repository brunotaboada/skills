# Sample Order Service

This is a sample output from the `spring-boot-microservice` skill generator.

## Generated Structure

```
order-service/
├── pom.xml
├── src/
│   ├── main/
│   │   ├── java/com/example/orderservice/
│   │   │   ├── OrderServiceApplication.java
│   │   │   ├── config/
│   │   │   ├── controller/
│   │   │   │   └── OrderController.java
│   │   │   ├── service/
│   │   │   │   └── OrderService.java
│   │   │   ├── repository/
│   │   │   │   └── OrderRepository.java
│   │   │   ├── model/
│   │   │   │   ├── entity/Order.java
│   │   │   │   └── dto/OrderResponse.java
│   │   │   └── exception/
│   │   │       └── GlobalExceptionHandler.java
│   │   └── resources/
│   │       ├── application.yml
│   │       └── logback-spring.xml
│   └── test/
│       └── java/com/example/orderservice/
│           └── OrderServiceApplicationTests.java
└── .gitignore
```

## Quick Start

```bash
# Generate
python scripts/generate_project.py --name order-service --group com.example --java 21

# Run
cd order-service
mvn spring-boot:run

# Verify health
curl http://localhost:8080/actuator/health
# {"status":"UP","groups":["liveness","readiness"]}

# Check metrics
curl http://localhost:8080/actuator/prometheus
```

## Validation

```bash
bash scripts/validate_project.sh ./order-service
# [PASS]  pom.xml found
# [PASS]  Dependency: spring-boot-starter-web present
# [PASS]  Dependency: spring-boot-starter-actuator present
# [PASS]  Health probes configured
# [PASS]  Graceful shutdown configured
# === Results ===
# Errors:   0
# Warnings: 0
# PASSED
```
