from pathlib import Path
from latest_updates import UpdateChecker

SOURCES = (
    {"id":"github-actions","title":"GitHub Actions documentation and releases","url":"https://docs.github.com/en/actions","why":"Workflow syntax, runners and supply-chain controls change delivery behavior.","learnNext":"Review reusable workflows, OIDC, dependency pinning and concurrency for your pipelines.","bundledAt":"2026-12-08"},
    {"id":"docker-engine","title":"Docker Engine release notes","url":"https://docs.docker.com/engine/release-notes/","why":"Engine, BuildKit and security fixes affect image builds and runtime compatibility.","learnNext":"Check builder and base-image compatibility before promoting a new engine version.","bundledAt":"2026-12-08"},
    {"id":"kubernetes-releases","title":"Kubernetes releases and patch support","url":"https://kubernetes.io/releases/","why":"Supported Kubernetes versions determine API compatibility, security patches and cluster-upgrade windows.","learnNext":"Map your control-plane and kubectl/skew policy to a supported release before upgrades.","bundledAt":"2026-12-08"},
    {"id":"azure-devops","title":"Azure DevOps release notes","url":"https://learn.microsoft.com/azure/devops/release-notes/","why":"Agent, service and pipeline changes can affect hosted and self-hosted delivery systems.","learnNext":"Review announced changes against tasks, extensions and deployment gates in use.","bundledAt":"2026-12-08"},
    {"id":"aws-codepipeline","title":"AWS CodePipeline documentation","url":"https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome.html","why":"Pipeline integrations, IAM permissions and deployment actions evolve within AWS.","learnNext":"Validate region availability, OIDC/IAM and rollback behavior for the next AWS release change.","bundledAt":"2026-12-08"},
    {"id":"google-cloud","title":"Google Cloud release notes","url":"https://cloud.google.com/release-notes","why":"Cloud Build, Deploy, registries and GKE services receive cross-region and feature updates.","learnNext":"Filter official notes to the managed services used by the target delivery architecture.","bundledAt":"2026-12-08"},
)

def update_checker(root: Path) -> UpdateChecker:
    return UpdateChecker(SOURCES, root / ".data" / "latest-updates.json", user_agent="cicd-academy/latest-updates")