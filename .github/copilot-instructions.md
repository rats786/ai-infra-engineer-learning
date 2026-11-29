# Repository instructions

## Execution approval and deployment tooling

- Before manually executing code, builds, tests, Docker commands, Make targets, or Kubernetes operations, present the exact commands and expected side effects for user review and wait for explicit approval.
- Prefer an available MCP server/tool over CLI or direct API calls whenever it can perform the requested operation. Before any CLI command or external API call, present the exact action and expected side effects for review and wait for explicit approval.
- Read-only inspection of source files, manifests, repository state, and documentation does not require execution approval. Any command that builds, starts, stops, changes, deploys, deletes, or installs requires approval.
- Use Docker Compose for local Project 102 deployment, health checks, and integration testing. Do not use a Make target for local Docker Compose lifecycle operations.
- Use the repository Makefile for Project 102 Kubernetes deployment, deletion, status, port forwarding, and testing.
- Kubernetes Make targets must invoke checked-in manifests/Kustomize configurations through declarative `kubectl apply -f` or `kubectl apply -k` workflows. Do not implement imperative Kubernetes mutations.
- Separate configuration-only work from runtime execution: changing files is allowed after the normal implementation request, but starting services or running tests must be a separately approved action.

## Kubernetes deployments and configuration

- Treat checked-in Kubernetes manifests and Kustomize configurations as the source of truth. Deploy or update resources declaratively with `kubectl apply -f`, `kubectl apply -k`, or an approved GitOps workflow.
- Do not use imperative commands or cluster/UI edits to create, modify, scale, or delete deployed resources or configuration (including Secrets). If a change is needed, update the declarative configuration first.
- Do not make manual changes to a cluster or its configuration unless the user explicitly approves them beforehand.
- Keep secret values out of source control. Manage Secrets only through an explicitly approved, secure declarative workflow; do not create ad hoc cluster-only credentials.
