# CI/CD Engineering Academy

A no-dependency terminal and browser academy for continuous integration,
continuous delivery/deployment, delivery platforms, application-specific
pipelines, cloud deployment and technical interview preparation.

## Learning tracks

- **CI/CD Foundations**: SCM, trunk development, pipeline-as-code, caching,
  matrices, artifacts, provenance, quality gates, promotion, rollback
- **Pipeline Platforms**: GitHub Actions, GitLab CI, Jenkins, Azure Pipelines,
  Argo CD/Flux, reusable templates, runners and concurrency
- **Java**: Maven/Gradle, tests, Testcontainers, coverage, packaging, JAR/image,
  JVM/container settings, probes, scanning
- **Python**: venv/uv/Poetry, pyproject, pytest, lint/type checks, wheels,
  containers, FastAPI/Django-style services, security
- **AI Agents/Models**: model/prompt/data lineage, evaluation, tool policy,
  prompt injection, RAG, GPU artifacts, gateways, canary and observability
- **AWS**: CodeBuild/CodePipeline, ECR, ECS, EKS, Lambda, S3/CloudFront,
  OIDC, IaC, CloudWatch and multi-account delivery
- **Azure**: Azure Pipelines, workload identity, ACR, AKS, App Service,
  Container Apps, Functions, Bicep/Terraform, Monitor and Key Vault
- **Google Cloud**: Cloud Build/Deploy, Artifact Registry, GKE, Cloud Run,
  Functions, Workload Identity, infrastructure and Secret Manager
- **Delivery/Security/SRE**: rolling, blue-green, canary, feature flags,
  expand-contract migration, supply chain, policy, DORA, SLO and audit
- **Docker and Kubernetes Integration**: Dockerfiles, multi-stage builds,
  Compose, BuildKit, images/digests, scanning/SBOM, Deployments, probes,
  ConfigMaps/Secrets, scaling/PDB, Ingress/Gateway, RBAC, Helm, Kustomize and GitOps
- **Docker Deep Dive**: image/container/registry concepts, layers, CLI,
  networking, volumes, health, security and multi-architecture publishing
- **Kubernetes Deep Dive**: architecture, workloads, services, storage, config,
  probes, scaling, scheduling, RBAC, GitOps and troubleshooting
- **Real-Time Integration Labs**: local Compose/Kubernetes through registry,
  secrets, database migration, GitOps, cloud deployment and rollback
- **Java Microservices Cloud Automation**: end-to-end Maven/Gradle → Docker →
  registry → Kubernetes → AWS/Azure/GCP, migrations, messaging contracts,
  observability, canary and rollback
- **Interview Preparation**: fundamentals, testing, architecture, cloud,
  databases, Java/Python/AI, failure scenarios and leadership

Each topic includes:

- concept
- real production usage
- caution/trap
- interview answer or angle
- pipeline, CLI or IaC example
- copyable command block where applicable
- official reference
- local studied/review progress

## Command-line academy

PowerShell:

```powershell
python C:\Agents\cicd\runManually.py
```

Git Bash:

```bash
python /c/Agents/cicd/runManually.py
```

Ubuntu/WSL:

```bash
python3 /mnt/c/Agents/cicd/runManually.py
cd /mnt/c/Agents/cicd
./runManually.py
./runManuallyUi.sh
# If a copied filesystem lost executable bits:
bash ./runManuallyUi.sh
```

Choose a track, group and topic. A complete formatted lesson opens immediately,
followed by Copy, Copy commands, self-review, mark-studied, Previous, Next, Back
and Quit.

Direct commands:

```powershell
python C:\Agents\cicd\runManually.py --list --track java
python C:\Agents\cicd\runManually.py --track ai --topic ai-agent-and-model-observability --show
python C:\Agents\cicd\runManually.py --track aws --topic aws-amazon-ecs-task-definitions-and-service-deployments --show
python C:\Agents\cicd\runManually.py --track interview --topic interview-what-is-ci --show
python C:\Agents\cicd\runManually.py --track interview --topic interview-how-would-you-design-a-canary --copy-commands
python C:\Agents\cicd\runManually.py --track containers --list
python C:\Agents\cicd\runManually.py --track java-cloud --list
python C:\Agents\cicd\runManually.py --track docker --list
python C:\Agents\cicd\runManually.py --track kubernetes --list
python C:\Agents\cicd\runManually.py --track integration-labs --list
python C:\Agents\cicd\runManually.py --progress
```

## Browser academy

PowerShell:

```powershell
python C:\Agents\cicd\runManuallyUi.py
```

Chrome:

```powershell
python C:\Agents\cicd\runManuallyUi.py --browser chrome
```

Firefox/Mozilla:

```powershell
python C:\Agents\cicd\runManuallyUi.py --browser firefox
```

Git Bash:

```bash
./runManuallyUi.sh --browser chrome
```

Ubuntu/WSL:

```bash
python3 /mnt/c/Agents/cicd/runManuallyUi.py --browser firefox
```

Browser features:

- track/group/search filtering
- Previous/Next
- full concept, usage, caution, interview and example views
- copy pipeline or command block
- mark studied and 1-5 self-review
- interview mode with question, strong answer, trap and follow-up
- explicit empty state and filter reset
- local, private progress

The server binds to `127.0.0.1:8767`. Add `--port 0` to select a free port or
`--no-browser` to start without opening a browser.

## Example category commands

```bash
# Java
mvn -B -ntp clean verify
./gradlew --no-daemon clean test

# Python
uv sync --locked
pytest -q
ruff check .
mypy src

# Kubernetes/GitOps
kubectl diff -f deploy/
kubectl rollout status deployment/api -n payments
argocd app sync payments

# Java microservice end-to-end
./mvnw -B clean verify
docker build -t "$IMAGE:$VERSION" .
trivy image "$IMAGE:$VERSION"
docker push "$IMAGE:$VERSION"
kubectl diff -k deploy/overlays/prod
kubectl apply -k deploy/overlays/prod
kubectl rollout status deployment/payments -n payments

# AWS
aws ecr describe-images --repository-name app
aws ecs update-service --cluster prod --service api --task-definition api:42

# Azure
az acr build --registry "$ACR" --image app:"$VERSION" .
az webapp deployment slot swap --slot green --target-slot production

# Google Cloud
gcloud builds submit --tag "$REGION-docker.pkg.dev/$PROJECT/apps/api:$VERSION"
gcloud run services update-traffic api --to-latest
```

Commands are educational examples. Adapt resource names, identities, regions,
versions and permissions to the reviewed target environment. Never put secrets
in source, pipeline variables or command lines.

## Tests

```powershell
python -m unittest discover -s C:\Agents\cicd\tests -v
```

No third-party Python dependency is required.

## Latest Updates capability

Choose **Latest Updates** in the terminal menu or browser, or run `python runManually.py --latest`. The no-third-party checker visits a bounded list of official HTTPS sources, stores checked-at/fingerprint results in ignored `.data/latest-updates.json`, and labels each result **ONLINE** or **FALLBACK**. It also explains why the source matters and the next learning step. Use `--latest-cache` for cached/bundled metadata with no network access.

Official URLs checked:

- https://docs.github.com/en/actions
- https://docs.docker.com/engine/release-notes/
- https://kubernetes.io/releases/
- https://learn.microsoft.com/azure/devops/release-notes/
- https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome.html
- https://cloud.google.com/release-notes

A changed fingerprint means the official page changed; it is not a parsed release or feature claim. The app never fabricates exact versions or features and uses cached/local metadata when connectivity or TLS fails. Read the linked official page, release notes and migration guidance before changing pipeline, cluster or platform versions.
