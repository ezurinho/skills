---
name: k8s-review
description: Reviews or writes Kubernetes manifests and Helm charts for reliability, security, and resource best practices (probes, requests/limits, securityContext, rollout strategy, PDBs). Use when the user asks to deploy to Kubernetes, review YAML or a Helm chart, or debug pods that crash, restart, or fail to schedule.
---

# Kubernetes Review

Check that a workload will survive rollouts, node failures, and load, and that it can't do more than it needs to.

## Reliability

- **Probes**: `readinessProbe` on every serving container. Add a `livenessProbe` only for a real deadlock-detection endpoint; it must not depend on downstream services, or one database blip restarts every pod. Add a `startupProbe` for slow starters instead of a huge `initialDelaySeconds`.
- **Resources**: set `requests` for CPU and memory based on observed usage; set a memory `limit`. CPU limits cause throttling; leave them off unless the cluster requires them.
- **Replicas & disruption**: `replicas >= 2` for anything user-facing, a `PodDisruptionBudget`, and `topologySpreadConstraints` or pod anti-affinity across nodes/zones.
- **Rollouts**: `RollingUpdate` with `maxUnavailable: 0` for serving workloads; graceful shutdown: the app handles SIGTERM, and `terminationGracePeriodSeconds` is longer than its drain time (add a short `preStop` sleep if the load balancer deregisters slowly).
- **Images**: an immutable tag or digest, never `latest`.
- **Config**: ConfigMaps/Secrets instead of baked-in config; external secret stores when available.

## Security

```yaml
securityContext:              # container level
  runAsNonRoot: true
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true   # mount an emptyDir for /tmp if needed
  capabilities:
    drop: ["ALL"]
  seccompProfile:
    type: RuntimeDefault
```

- `automountServiceAccountToken: false` unless the pod calls the Kubernetes API; otherwise a dedicated ServiceAccount with a minimal Role.
- No `hostNetwork`, `hostPID`, `hostPath`, or `privileged` without a documented reason.
- A NetworkPolicy that restricts ingress (and egress where feasible).

## Hygiene

Consistent labels (`app.kubernetes.io/name`, `app.kubernetes.io/instance`, `app.kubernetes.io/version`), selectors that match exactly, explicit namespaces, and a Service `targetPort` that matches the container port name.

## Debugging failing pods

```bash
kubectl get pods -o wide
kubectl describe pod <pod>              # Events: scheduling, image pull, probe failures, OOMKilled
kubectl logs <pod> -c <container> --previous
kubectl get events --sort-by=.lastTimestamp
```

`CrashLoopBackOff` → read the previous logs; `OOMKilled` → raise the memory limit or fix the leak; `Pending` → requests too big, node selectors/taints, or unbound PVCs; `ImagePullBackOff` → tag or registry credentials.

## Output

List findings by severity with the exact YAML path (`spec.template.spec.containers[0].resources`) and a corrected snippet. Validate changed manifests with `kubectl apply --dry-run=server` or `helm template | kubeconform` when available.
