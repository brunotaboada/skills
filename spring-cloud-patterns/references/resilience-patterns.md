# Resilience Patterns with Resilience4j

## Table of Contents
1. [Circuit Breaker](#circuit-breaker)
2. [Retry](#retry)
3. [Rate Limiter](#rate-limiter)
4. [Bulkhead](#bulkhead)
5. [Time Limiter](#time-limiter)
6. [Pattern Composition](#pattern-composition)
7. [Monitoring](#monitoring)

---

## Circuit Breaker

### State Machine

```
    CLOSED  ───(failure threshold reached)───>  OPEN
      ^                                          │
      │                                    (wait duration)
      │                                          │
      └───(success in half-open)───  HALF_OPEN  <─┘
```

### Configuration Explained

```yaml
resilience4j:
  circuitbreaker:
    instances:
      payment-service:
        sliding-window-type: COUNT_BASED       # or TIME_BASED
        sliding-window-size: 10                # Last 10 calls
        minimum-number-of-calls: 5             # Min calls before evaluating
        failure-rate-threshold: 50             # 50% failure = open
        slow-call-rate-threshold: 80           # 80% slow = open
        slow-call-duration-threshold: 3s       # Define "slow"
        wait-duration-in-open-state: 10s       # Time in OPEN before HALF_OPEN
        permitted-number-of-calls-in-half-open-state: 3
        automatic-transition-from-open-to-half-open-enabled: true
```

### Fallback Patterns

```java
// 1. Return cached/default value
private PaymentResponse paymentFallback(PaymentRequest req, Throwable ex) {
    return PaymentResponse.pending(req.getOrderId());
}

// 2. Call alternative service
private PaymentResponse paymentFallback(PaymentRequest req, Throwable ex) {
    return backupPaymentService.process(req);
}

// 3. Queue for later processing
private PaymentResponse paymentFallback(PaymentRequest req, Throwable ex) {
    messageQueue.send(new DeferredPayment(req));
    return PaymentResponse.queued(req.getOrderId());
}
```

---

## Retry

```yaml
resilience4j:
  retry:
    instances:
      inventory-service:
        max-attempts: 3
        wait-duration: 1s
        exponential-backoff-multiplier: 2    # 1s, 2s, 4s
        exponential-max-wait-duration: 10s
        retry-exceptions:
          - java.io.IOException
          - java.net.SocketTimeoutException
        ignore-exceptions:
          - com.example.BusinessException     # Don't retry business errors
```

**Rules:**
- Always use exponential backoff with jitter
- Set max-attempts to 3 (more = cascading load)
- Only retry on transient errors (IO, timeout)
- Never retry on 4xx client errors

---

## Rate Limiter

```yaml
resilience4j:
  ratelimiter:
    instances:
      external-api:
        limit-for-period: 100              # Max 100 calls
        limit-refresh-period: 1s           # Per second
        timeout-duration: 500ms            # Wait time if limit reached
```

Use when calling external APIs with rate limits.

---

## Bulkhead

```yaml
resilience4j:
  bulkhead:
    instances:
      payment-service:
        max-concurrent-calls: 25           # Max parallel calls
        max-wait-duration: 500ms           # Wait if bulkhead is full
  thread-pool-bulkhead:
    instances:
      payment-service:
        max-thread-pool-size: 10
        core-thread-pool-size: 5
        queue-capacity: 50
```

Prevents one failing service from consuming all threads.

---

## Time Limiter

```yaml
resilience4j:
  timelimiter:
    instances:
      payment-service:
        timeout-duration: 5s
        cancel-running-future: true
```

Always use with `CompletableFuture` return types.

---

## Pattern Composition

### Recommended Order

```
Retry( CircuitBreaker( RateLimiter( TimeLimiter( Bulkhead( function ) ) ) ) )
```

Spring annotations (outermost applied first):
```java
@Bulkhead(name = "payment")
@TimeLimiter(name = "payment")
@RateLimiter(name = "payment")
@CircuitBreaker(name = "payment", fallbackMethod = "fallback")
@Retry(name = "payment")
public CompletableFuture<Response> call() { ... }
```

---

## Monitoring

### Actuator Endpoints

```
GET /actuator/circuitbreakers           # All circuit breaker states
GET /actuator/circuitbreakerevents      # Recent events
GET /actuator/retries                   # Retry metrics
GET /actuator/ratelimiters              # Rate limiter states
```

### Prometheus Metrics

```
resilience4j_circuitbreaker_state{name="payment-service"} # 0=CLOSED, 1=OPEN, 2=HALF_OPEN
resilience4j_circuitbreaker_calls_seconds_count
resilience4j_circuitbreaker_failure_rate
resilience4j_retry_calls_total
```

### Alerting Rules

- Alert when circuit breaker is OPEN for > 5 minutes
- Alert when retry rate exceeds 20% of total calls
- Alert when bulkhead rejection rate > 0
