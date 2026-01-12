# Deploying OmicsDB (Managed Services)

This guide explains how to deploy OmicsDB using managed services (MongoDB Atlas, RDS Postgres, Neo4j Aura) and Helm to a Kubernetes cluster.

## Prerequisites
- A Kubernetes cluster (EKS, GKE, AKS, or self-managed) with `kubectl` configured.
- Helm 3 installed locally and on your CI runner.
- Managed services provisioned:
  - MongoDB Atlas database + connection string
  - PostgreSQL (RDS / Cloud SQL) + connection string
  - Neo4j Aura or managed Neo4j endpoint + credentials
- A container registry to host images (GitHub Container Registry or Docker Hub).
- Secrets stored securely (GitHub Secrets for CI, or Kubernetes secrets / external-secrets for cluster).

## Steps

1) Build & push backend image

```bash
# build and push to GHCR or DockerHub
docker build -t ghcr.io/<OWNER>/<REPO>/backend:latest -f backend/Dockerfile .
docker push ghcr.io/<OWNER>/<REPO>/backend:latest
```

2) Create Kubernetes secrets (example)

```bash
kubectl create secret generic omicsdb-secret \
  --from-literal=jwt="<JWT_SECRET>" \
  --namespace default

# For other secrets, you can either use Kubernetes secrets or an external secrets operator.
```

3) Prepare Helm values

Create a `values.prod.yaml` with the following keys set:

```yaml
image:
  repository: ghcr.io/<OWNER>/<REPO>/backend
  tag: "latest"
env:
  POSTGRES_URI: "postgresql://<user>:<pass>@<host>:5432/omicsdb"
  MONGODB_URI: "mongodb+srv://<user>:<pass>@cluster.mongodb.net/omicsdb"
  NEO4J_URI: "bolt://<host>:7687"
  NEO4J_USER: "neo4j"
  NEO4J_PASSWORD: "<password>"
```

4) Install or upgrade the Helm release

```bash
helm upgrade --install omicsdb charts/omicsdb -f values.prod.yaml
```

5) Run migrations (the chart includes a Job and it runs as a Helm hook).

When you run `helm upgrade --install`, the chart's migrations Job is executed as a Helm hook (`pre-upgrade, post-upgrade, post-install`). Helm will wait for the hook to finish when you run with `--wait`.

The chart also provides a `helm test` hook that runs a short Postgres connectivity & sanity Job (checks Postgres is reachable and a basic query runs). The CI deploy workflow runs `helm test` after the release is applied; if the test fails, logs from the test Job are collected as an artifact for debugging.

Use either plain values or a Kubernetes secret to provide sensitive connection strings:

- Provide raw values in `values.prod.yaml` (less secure):

```yaml
env:
  POSTGRES_URI: "postgresql://<user>:<pass>@<host>:5432/omicsdb"
  MONGODB_URI: "mongodb+srv://<user>:<pass>@cluster.mongodb.net/omicsdb"
```

- Or provide a secret and set `envSecret.name` (recommended):

```bash
kubectl create secret generic omicsdb-credentials \
  --from-literal=POSTGRES_URI='postgresql://...' \
  --from-literal=MONGODB_URI='mongodb+srv://...' \
  --from-literal=jwt='<JWT_SECRET>'

# In values.prod.yaml
envSecret:
  name: omicsdb-credentials
```

Now install/upgrade and wait for the release and hooks to complete:

```bash
helm upgrade --install omicsdb charts/omicsdb -f values.prod.yaml --wait
```

6) Verify deployment

```bash
kubectl get pods -l app.kubernetes.io/name=omicsdb
kubectl port-forward svc/omicsdb-<release> 8000:8000
curl http://localhost:8000/health
```

## CI: deploy workflow (high-level)
- Add `KUBE_CONFIG` (base64) as a secret in GitHub Actions or configure GitHub Actions OIDC with your cluster.
- Add a deploy job that:
  - Logs into your registry and pushes images
  - Runs `helm upgrade --install` with production values
  - Waits for rollout (kubectl rollout status)
  - Runs a smoke test that calls `/health` and optionally runs an ETL circuit test

## Notes & recommendations
- Use `external-secrets` to sync secrets from Vault/Secrets Manager into Kubernetes rather than committing secrets into Helm values.
- Run backups for Postgres (RDS snapshots/date-based), MongoDB (Atlas Backup), and Neo4j (Aura managed backups).
- Use a GitOps workflow for production (ArgoCD/Flux) when you have more frequent deploys.

If you'd like, I can scaffold a `values.prod.yaml` and a sample GitHub Actions deploy workflow that uses a base64 `KUBE_CONFIG` secret to run `helm` and run the smoke tests for you.
