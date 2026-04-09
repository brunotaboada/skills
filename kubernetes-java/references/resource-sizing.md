# Kubernetes Resource Sizing for JVM Applications

## Table of Contents
1. [JVM Memory Model in Containers](#jvm-memory-model-in-containers)
2. [Sizing Profiles](#sizing-profiles)
3. [CPU Sizing](#cpu-sizing)
4. [Autoscaling Configuration](#autoscaling-configuration)

---

## JVM Memory Model in Containers

### Memory Components

```
Total Container Memory
├── JVM Heap (-Xmx / MaxRAMPercentage)
├── Metaspace (~100-200MB)
├── Thread stacks (1MB per thread * thread count)
├── Code cache (~50-100MB)
├── Direct buffers (NIO)
└── OS overhead (~50MB)
```

### Golden Rule

**Container memory limit = JVM heap * 1.33 (approximately)**

Or use `MaxRAMPercentage=75.0` to let the JVM calculate:

```
JVM heap = 75% of container limit
Remaining 25% = metaspace + threads + buffers + OS
```

### Common Pitfalls

| Pitfall | Consequence | Solution |
|---|---|---|
| No memory limit | JVM uses all node memory | Always set limits |
| Limit = heap | OOMKilled | Set limit > heap + overhead |
| No `-XX:+UseContainerSupport` | JVM ignores cgroup limits | Add flag (default in JDK 11+) |
| Too many threads | OOM from stack allocation | Limit thread pools, use virtual threads |

---

## Sizing Profiles

### Small (Lightweight API, < 100 RPS)

```yaml
resources:
  requests:
    cpu: 250m
    memory: 256Mi
  limits:
    cpu: 1000m
    memory: 512Mi
```

JVM: Heap ~384MB, 20-30 threads

### Medium (Standard Service, 100-1000 RPS)

```yaml
resources:
  requests:
    cpu: 500m
    memory: 512Mi
  limits:
    cpu: 2000m
    memory: 1Gi
```

JVM: Heap ~768MB, 50-100 threads

### Large (Data-Intensive, > 1000 RPS)

```yaml
resources:
  requests:
    cpu: 1000m
    memory: 1Gi
  limits:
    cpu: 4000m
    memory: 2Gi
```

JVM: Heap ~1.5GB, 100-200 threads

---

## CPU Sizing

### Request vs Limit

- **Request**: Guaranteed CPU; set to average utilization
- **Limit**: Maximum burst; set to 2-4x request
- High limit:request ratio = burstable; good for web services
- Low ratio (1:1) = guaranteed; good for latency-sensitive services

### CPU Throttling

Kubernetes uses CFS (Completely Fair Scheduler) which can cause
latency spikes. For latency-sensitive Java services:

- Set CPU limit >= 2000m to avoid aggressive throttling
- Consider removing CPU limits entirely (set only requests)
- Monitor `container_cpu_cfs_throttled_seconds_total`

---

## Autoscaling Configuration

### HPA Targets for Java

```yaml
metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70   # Scale before saturation
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80   # JVM heap is relatively stable
```

### Scale-Down Protection

```yaml
behavior:
  scaleDown:
    stabilizationWindowSeconds: 300  # Wait 5 min before scale-down
    policies:
      - type: Percent
        value: 25               # Max 25% reduction per minute
        periodSeconds: 60
```

JVM startup is slow (5-30s). Aggressive scale-down causes:
1. Pods removed
2. Traffic spikes remaining pods
3. New pods spinning up (slow)
4. Possible cascading OOM/timeouts
