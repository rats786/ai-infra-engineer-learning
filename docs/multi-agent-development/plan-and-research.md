# Multi-agent development for Project 103: approved direction and research

## Status and boundaries

The user approved the first-milestone approach; implementation, cloud feasibility checks, and detailed contracts remain subject to the separate approvals and decision gates below. The original request is preserved in [original-request.md](original-request.md). See [README.md](README.md) for the current handoff status.

The selected branch is `feature/spec-kit-multi-agent`, based on `feature/k8s-remediation-docs` at `d11ada5169e67720178ea54f2af525a18ad72722`. Recheck repository state before subsequent work.

## Problem and outcome

Explore a specialized cloud-agent development team, starting with Project 103 remediation and growing toward reliable orchestration. Aim for demonstrable, reviewable software outcomes rather than agent count or autonomous activity. Keep the system, agent prompts, implementation details and Project 103 feature scope subject to user discussion.

## Spec Kit and reusable specialists: research update

The user asked to explore GitHub Spec Kit for contracts and existing agents/skills to avoid building specialist profiles from scratch. **User-selected direction:** plan for the reviewed core Copilot integration with interactive, individually approved steps. This does not authorize installation or execution.

### Spec Kit fit

- [Spec Kit](https://github.github.com/spec-kit/) is a spec-driven development toolkit, not by itself a team of independent cloud agents. Its Copilot integration generates skills under `.github/skills/speckit-<command>/SKILL.md`; cloud skill discovery and permissions must be verified in the target environment.
- **User-selected layout:** the default Copilot skills layout, alongside four separate role profiles. The inspected checkout currently has no root `.specify/`, `specs/`, `.github/skills/`, `.github/agents/` or `.github/hooks/`; recheck state and generated conflicts at execution time.
- **User-selected invocation:** plan for explicit human invocation of core Spec Kit skills and disabled event handlers, subject to verifying both options and actual behavior in the selected version and cloud surface. Documented `--no-model-invocation` is not a hard access-control boundary; the agent may still read skill files, and support varies. Verify combined options rather than assume.
- **User-selected scope:** start with core components only; defer community extensions and automation bundles. The selected release may scaffold a bundled workflow even when not requested; inventory and leave it unused unless separately reviewed and approved.
- Its process can produce a constitution, feature `spec.md`, technical `plan.md`, task breakdown, requirements checklist and cross-artifact analysis. **User-selected scope:** capture existing repository-wide guardrails in the constitution and place Project 103 requirements in its feature spec. The constitution must mirror already-agreed rules; it cannot enforce approvals by itself.
- **User-selected feature organization:** separate specifications for the agent-development workflow and the Project 103 mock API slice. Define their dependency and avoid shared active-feature-state collisions.
- Map planner to clarify/specify/plan/tasks, developer to one approved task, tester/security to independently review the spec and exact implementation SHA, and human to approve each handoff and action. All exact response schemas and status codes remain proposed, not accepted; the user chose to defer detailed API schema decisions to Spec Kit clarification.
- Existing-project initialization writes files and its documented `--here --force` can replace conflicting managed paths; first inspect existing files and determine a safe version-pinned approach and exact expected changes. Never overwrite user work. Installation, initialization, hooks, scripts and execution each require applicable separate approval.
- [Copilot integration](https://github.github.com/spec-kit/integrations/copilot.html) documents native event hooks and headless workflow dispatch adding `--yolo` by default. **Do not run headless workflows or hooks automatically**; the documented environment flag suppresses `--yolo`, but that alone does not establish per-action approval enforcement. Validate manually before any use.
- Spec Kit process commands run inside an agent, not as ordinary shell commands. Start as separate, human-reviewed interactive steps rather than its bundled automated workflow; its review gates do not implement every required handoff, CLI/API, or runtime approval.
- The [quickstart](https://github.github.com/spec-kit/quickstart.html) says active feature state is stored in `.specify/feature.json`, not derived from Git branch. Define isolation before concurrent work to prevent the wrong feature being used.
- Current [core docs](https://github.github.com/spec-kit/overview/core.html) document `SPECIFY_FEATURE_NO_PERSIST` plus `SPECIFY_FEATURE_DIRECTORY` for concurrent features; confirm behavior in the selected pinned release before considering concurrency. The feature path override is not confined to the repository by the tool, so validate its resolved location.
- **User-selected sequencing:** prepare the two feature specs sequentially and verify active feature before every step. Copilot skills invocation, scripts and feature selection are separate from the Git branch.
- **User-selected provisional pin:** [Spec Kit v1.5.1](https://github.com/github/spec-kit/releases/tag/v1.5.1). Recheck advisories and compatibility before installation; this selection is not authorization to install. Tagged v1.5.1 docs confirm the documented skills layout, manual-invocation option and event-disable option individually; test combined behavior and target-surface enforcement after approval.
- `.github/agents/` profiles define roles, while `.github/skills/` give an agent procedures and resources. They are complementary; a skill does not independently execute as a cloud teammate, grant a safe permission boundary, or guarantee cloud dispatch/handoffs.

### Reusable candidates (research leads, not approved for installation)

| Need | Candidate and verified caveat |
| --- | --- |
| Spec and planner | Spec Kit core skills; [task-planner](https://github.com/github/awesome-copilot/blob/main/agents/task-planner.agent.md) is a reference, but demands its own researcher, several files and broad tool access, so unsuitable unchanged |
| Python/FastAPI | [FastAPI Pro](https://github.com/wshobson/agents/blob/main/plugins/api-scaffolding/agents/fastapi-pro.md) is a third-party MIT-licensed role candidate; it targets another agent ecosystem, includes a model setting and overly broad capabilities, so translate and narrowly adapt for Copilot rather than install unchanged. [FastAPI OpenAPI plugin](https://github.com/github/awesome-copilot/tree/main/plugins/openapi-to-application-python-fastapi) generates whole apps and is not obviously a safe fit for an existing scaffold. No verified drop-in minimal Python/FastAPI cloud profile found yet. |
| Testing | [QA agent](https://github.com/github/awesome-copilot/blob/main/agents/qa-subagent.agent.md) gives useful requirement-traced edge-case testing but includes execution, editing and delegation tools and needs adaptation and explicit approvals. [pytest-coverage skill](https://github.com/github/awesome-copilot/blob/main/skills/pytest-coverage/SKILL.md) insists on 100% line coverage and repeated runs, so reject unchanged for this pilot. |
| Security | [Security-review skill](https://github.com/github/awesome-copilot/tree/main/skills/security-review) offers a review workflow; inspect all referenced assets and tool requirements before deciding. [Security reviewer agent](https://github.com/github/awesome-copilot/blob/main/agents/se-security-reviewer.agent.md) enables editing and mandates reports; it also presents input sanitization as a complete prompt-injection defense. Do not copy unchanged; adapt with read-only scope and sound threat-model controls. |
| Later platform/CI | [Kubernetes SRE](https://github.com/github/awesome-copilot/blob/main/agents/platform-sre-kubernetes.agent.md) and [DevOps expert](https://github.com/github/awesome-copilot/blob/main/agents/devops-expert.agent.md) are starting references, not authority to execute deployments; adjust for declarative manifests, user-approved actions and project needs. |

Awesome Copilot is community-contributed. Vet source, provenance, licenses, exact version/commit, frontmatter/tool aliases, scripts, hooks, MCP configuration, network and secrets access, prompt-injection assumptions and repository-rule conflicts; review generated diff. The repository-level MIT licenses for Spec Kit and Awesome Copilot require retaining their copyright and license notice when copying substantial portions; verify per-component terms and third-party licenses before reuse. Prefer a few concise adapted profiles and vetted skills, not bulk plugins or unreviewed execution. Unrecognized tool aliases may be ignored depending on the surface; verify actual permissions.

### Candidate adoption sequence (requires further user decisions and approvals)

1. **User-selected sequencing:** after implementation and individual runtime approvals, check basic cloud approval controls before setup. Check branch-specific agent and skill discovery after draft profile and skill files exist. Pause or use the previously agreed fallback if the required controls cannot be verified; do not treat discovery as verified before the artifacts exist.
2. With separate approvals after the plan is accepted, check version/prerequisites, select and pin a release, assess existing files and side effects, and create the agreed branch. Preserve the prompt and research. Do not install or run any of this during research.
3. If approved, initialize on the branch only with a reviewed command and conflict-free baseline; review generated scripts, hooks, paths and diff. Disable or omit unneeded hooks/automation using verified supported options.
4. Human and planner write/review a constitution and, sequentially, draft a spec, plan, task breakdown and requirements checklist for each of the agent workflow and bounded Project 103 feature, as selected by the user. Confirm exact API response/error contract through Spec Kit clarification; no assumed approval from a failed question.
5. Adapt the smallest number of preexisting specialist definitions, explicitly restrict tools and conform to approval gates. Validate profiles and skill discovery in the actual surface before a real run.
6. **User-selected milestone gate:** first deliver Spec Kit setup, both draft specifications and four reviewed role profiles, then evaluate with the user. Review files and, where supported, perform individually approved cloud discovery checks; fall back as previously agreed if cloud enforcement or profile discovery is inadequate. Defer role demonstration tasks until after this evaluation. Do not start API implementation as part of this milestone.
7. After separate user approval, conduct the API pilot and iterate; compare manual roles, effort and review quality before expanding to additional agents or durable orchestration.

## Repository observations

- Project 103 is an LLM/RAG/FastAPI platform with Docker Compose, Kubernetes, observability and cloud GPU ambitions. Its existing review and `remediation/tracker.md` propose 18 items, but are a starting hypothesis, not a verified current-state audit.
- `src/api/main.py` still contains lifecycle and endpoint-related TODOs; `tests/test_api.py` contains placeholder tests with `pass`. A passing placeholder is not evidence of working functionality.
- The existing `/health` and `/readiness` return hard-coded positive results; `/v1/generate` is a placeholder, and `verify_api_key` currently accepts a missing key using a `test-key` fallback. The pilot must not imply actual inference or production readiness; authentication and exposure scope require an explicit decision.
- Existing model schemas have commented-out fields and unimplemented validators; the GPU server imports heavyweight dependencies at module import time. A CPU slice must address actual import and validation boundaries, not only replace endpoint responses.
- Root `.github/workflows/ci.yml` does not explicitly test Project 103. The project's `.github/workflows/llm-ci-cd.yml` is nested under the project rather than repository root and is not automatically discovered as a GitHub Actions workflow at that location. Inspect its actual content and relevance before deciding how to reuse it.
- The repository requires explicit approval before CLI/API actions and runtime execution, separates configuration from runtime, and mandates declarative Kubernetes and secure secret handling. Design policy enforcement around these restrictions rather than relying solely on prompt instructions.

## Options to evaluate

1. **GitHub-native starting point:** Copilot cloud custom agent profiles plus issues, PRs, Actions and human coordination. Low additional platform footprint; cloud sessions, their branch/PR restrictions, availability, pricing, profile discovery and permissions must be validated in this repository. A profile is a specialist definition, not an independent persistent agent or an orchestration system.
2. **Copilot SDK/CLI subagents:** specialized delegation in a parent session, including parallel independent tasks. This is different from independently dispatched cloud sessions. Assess environment-specific tools and instruction inheritance rather than assuming portability or autonomous cross-session handoff.
3. **Purpose-built software-agent platform:** OpenHands SDK separates agent, tools, workspaces and remote server; potentially more runtime control, with additional infrastructure, operations and isolation responsibilities.
4. **Workflow orchestrator plus coding agents:** LangGraph provides persistent checkpoints and interrupts; Microsoft Agent Framework describes typed workflows, checkpointing and human pauses; CrewAI offers role/task structures and flows, with deployment and human approval features dependent on edition/integration. They coordinate application workflows but do not by themselves guarantee safe GitHub cloud-agent dispatch, secure execution, or atomic external side effects. Evaluate only against concrete integration and operational needs.
5. **GitHub Agentic Workflows:** GitHub Actions-based agent workflows can propose issues, comments and PRs via declared safe outputs. Consider as a later GitHub-native automation option, not as permission to bypass the chosen human handoff and GitHub-change approvals. Check personal-account credentials, availability, cost, triggers, side effects and compiled workflows first.

**User-selected direction:** GitHub-native Copilot cloud agents first; evaluate external orchestration later. The human approves each agent handoff and all GitHub changes, including as the long-term design goal. Add durable orchestration only if demonstrated needs justify it.

The user reports having access to Copilot cloud-agent sessions for this repository. Verify environment-specific capabilities, available compute and costs before execution; access alone does not establish those details.

## Candidate team and contracts

- **Scrum/planning:** propose epics, dependencies, small issue briefs, acceptance criteria, risk and sprint reports in repository documents; create GitHub issues only after individual approval. Human owns priority, sprint commitment and approval.
- **Python/FastAPI developer:** implement scoped changes and provide evidence and PR notes.
- **Test specialist:** develop behavior-focused tests and report meaningful results; independently review on the relevant revision. Avoid overlapping edits or concurrent writes to the same files.
- **Security specialist:** read-only review/threat modeling and security tooling; report findings and evidence, not a substitute for independent human review or security controls.
- **Docker/local and Kubernetes:** distinct deployment environments, declarative configuration, no runtime/cluster actions without explicit approval.
- **CI/CD and IaC:** add only when corresponding work is real; narrowly scoped permissions and change boundaries.

**User-selected first profiles:** reusable repository-wide planner, Python developer, tester and security reviewer, with Project 103 boundaries supplied in each task brief. Adapt a few vetted community examples and write only the missing minimal role guidance. Add dedicated CI/CD, Docker, Kubernetes and IaC specialists when real work warrants them. A scoped CI task can be handled without prematurely defining a separate profile.

Each task contract should identify issue, base revision, allowed paths and tools, required inputs, acceptance checks, handoff artifact, dependencies, budget, approvals, and escalation/stop conditions. Roles may be combined or postponed; do not assume seven agents improve results.

### Default tool boundaries (proposed)

| Role | Default tool categories | Default output |
| --- | --- | --- |
| Planner | Read, search, edit approved specification documents | Draft Spec Kit artifacts and task briefs |
| Python developer | Read, search, edit approved task files | Scoped API changes and developer tests |
| Test specialist | Read, search | Return test review and proposed additions to the user |
| Security reviewer | Read, search | Return revision-pinned findings to the user; no edits |

**User-selected:** the developer and tester do not have default shell access; use a separately approved execution path for each test run. Spec Kit scripts likewise require separately approved execution. The tester and security reviewer return findings for user review; save or post reports only after approval. No GitHub-write or autonomous-delegation tools by default; human approves every GitHub change and handoff. Consider `disable-model-invocation: true` for explicit selection where supported, while verifying it does not replace host-side authorization. A tool list cannot alone enforce path boundaries or cloud-session branch behavior. Verify exact aliases, skill discovery and host-level permission controls before use, and pause if they cannot enforce the agreed gates.

### Proposed pilot roles and handoffs (discussion draft)

| Role | Input and boundaries | Output and handoff |
| --- | --- | --- |
| Planner / scrum | User goals, tracker, repository state; propose only, no unapproved GitHub writes | Draft epic, dependency-aware work items, acceptance criteria, risk and open decisions; human selects work and approves each handoff |
| Python developer | Approved issue brief and exact base SHA; agreed source paths; no infrastructure/runtime actions without separate approval | Proposed change with API contract, implementation, focused developer tests and known limitations; human reviews and approves next handoff |
| Test specialist | Approved brief, acceptance criteria and exact developer head SHA; focus on black-box behaviors and tests | **User-selected:** review developer tests and propose additional tests separately for human-approved integration; report tied to reviewed SHA; if source changes are necessary, report them rather than silently editing outside scope |
| Security reviewer | Approved diff, intended local threat boundary and exact head SHA; read-only by default | Severity-ranked actionable findings with evidence, limitations and unresolved risks; no claim that agent review proves security |
| CI task (dedicated specialist later) | Agreed test commands and permissions, repository-level workflow constraints | Draft CPU-only CI change and explain triggers, runner access, artifacts and approval implications; no deploy/publish |
| Human | All proposals, diffs, findings and requested actions | Approves each handoff, GitHub change and execution separately; decides resolution, merge and scope expansion |

Handoff record: task/role, goal and acceptance criteria; source PR/base/head SHA; allowed paths/tools; explicit approvals and prohibitions; exact requested validation and side effects; output artifact; findings/blockers; cost/turn limit and stop condition. A new commit invalidates affected review/test evidence and requires an approved re-review.

GitHub cloud `handoffs` profile metadata is ignored, so handoffs must be carried explicitly by the human and recorded in issue/PR briefs or approved documents. Avoid assuming that a separately launched agent can write the same branch: documented branch constraints depend on how the session is started. Human approval is required before invoking an agent on a PR or accepting its edits.

### Draft pilot backlog and dependencies

| Item | Owner | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P0: baseline and pilot brief | Planner + human | None | Confirm remediation branch revision, existing state and account capabilities; brief records API contract, local-only boundary, approvals and exclusions |
| P1: role contracts and research | Planner | P0 | Proposed specialists and original request/research preserved on agreed branch after approval; branch-only profile fallback documented |
| P2: API CPU vertical slice | Python developer | P0, P1 | Explicit mock mode; deterministic, labeled `POST /v1/generate`; truthful health/readiness; startup fails for missing auth key; input/auth failures handled; no GPU or external service required; implementation details and response contract agreed first |
| P3: independent test and security review | Test and security specialists | P2 revision | Focused passing tests for valid behavior, bad requests, missing/invalid key and unavailable backend; review of exact head SHA, findings and unresolved risks recorded; execution separately approved |
| P4: CPU CI proposal | Approved scoped role; dedicated CI specialist later | P2 test interface | **User-selected:** propose a root Actions workflow scoped to the pilot, minimum permissions, no publish/deployment; clearly disclose actions triggered on push/PR and obtain separate approval before enabling or executing |
| P5: human acceptance | Human | P3, P4 | Resolve relevant findings, refresh stale evidence, verify approved checks, compare with baseline, decide whether to expand. High/critical security findings block acceptance unless the user explicitly accepts the risk |

P2-P4 are drafts and may be split or ordered differently after deciding test ownership and integration. CI may be proposed without running; no automated testing or service startup is implied by approval of configuration changes.

### Draft API and test acceptance criteria

- Start only when mock mode has been explicitly selected and an API key has been provided through approved runtime configuration; absent or invalid configuration must fail with a clear error, never silently select mock or a default credential. Keep secret values out of the repository and logs.
- `POST /v1/generate` accepts a validated, non-blank prompt and returns a clearly labeled fixed mock response for any valid prompt, per user choice. It must not claim that a real model ran. Specify the exact response schema before implementation; timing fields, if present, need not be identical.
- Reject malformed or unsupported inputs and options explicitly with clear, non-secret-bearing errors; never silently ignore unsupported options such as streaming or temperature. Reject missing or invalid credentials on protected endpoints without executing generation; choose and document consistent HTTP status codes. Do not promise streaming, RAG, real inference, model performance, or unimplemented parameters.
- Health/readiness must describe actual service and configured backend state and not report a real model loaded or readiness when the mock backend is unavailable. **User-selected:** probes expose minimal status without authentication; generation requires authentication. `/health` indicates process liveness; `/readiness` returns 503 when the configured mock backend cannot serve requests.
- Focused tests cover explicit mode, missing key at startup, valid/invalid/missing key, valid generation, repeated deterministic output, invalid request, and truthful healthy/unavailable states. Tests use mock dependencies and require no network, GPU, external services or model download. Test failures must be real failures, not placeholder `pass` cases.
- Local-only is a deployment boundary to specify and verify (for example loopback binding and no public ingress), not a security guarantee of authentication. Document non-production limitations.

## Long-term orchestration roadmap (proposed, not authorized)

1. **Manual, traceable coordination:** human-approved handoffs with a shared task contract and revision-pinned evidence. GitHub issues/PRs become the work record only after individual approval; repository draft documents can precede them. This is the pilot.
2. **Assisted coordination:** after a separately approved run, have the planner produce read-only dependency/status summaries, proposed next actions and evidence links. A human continues to approve each handoff and every GitHub write. GitHub Agentic Workflows are one candidate for a later prototype, not an already authorized schedule or writer.
3. **Policy-gated workflow:** evaluate a small deterministic coordinator which receives explicit human approvals for every handoff and GitHub change and tracks task/revision state. Candidate transitions: proposed -> awaiting approval -> dispatched -> evidence available -> review pending -> accepted/blocked. Write operations and dispatch are distinct approval events; never use an agent's own approval as the human's approval.
4. **Durable multi-agent control plane:** only if cross-session recovery, long-running work, multiple repositories or integrations demand it, prototype GitHub Actions/Agentic Workflows against LangGraph or Microsoft Agent Framework. **User-selected record:** GitHub issues and PRs are the human-visible authoritative record of work and approvals; add separate runtime state only if needed. Link exact commit identifiers, reconcile missed/duplicate events and define recovery. No framework guarantees exactly-once GitHub actions.

The control plane should record run/task IDs, parent epic, input/agent/profile versions, immutable base/head SHA, action/approval identity and scope, state transition history, artifacts, check/review outcome, cost and expiry. Reject stale approvals and results when their scope or revision changes. Enforce least privilege and approval at the action boundary, not just in agent prompts. Define idempotency keys, retry budgets, cancellation, timeouts, dead-letter/escalation, observability, concurrency/branch conflict rules and human intervention.

Feasibility constraints:
- [GitHub's cloud-agent API](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-via-the-api) documents issue assignment including custom agent and base branch, but write permissions are broad; verify credentials, actual branch/profile support and the approval workflow before considering it.
- [GitHub Actions event rules](https://docs.github.com/actions/concepts/security/github_token) suppress most events caused by `GITHUB_TOKEN`, with documented exceptions including approved PR workflows and explicit dispatch. Do not design a chain that assumes each generated event launches the next.
- [Actions concurrency](https://docs.github.com/actions/using-jobs/using-concurrency) may replace pending runs by default; it is not a durable task queue. Specify queue behavior, deduplication and recovery.
- [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) restart the node on resume; side effects must be idempotent or deduplicated. A checkpoint does not make an external operation transactional.
- GitHub Agentic Workflows use Actions minutes and model inference; per-run AI credit caps do not by themselves bound all costs. Decide spending limits and inspect personal-account credential requirements before any prototype.
- **User-selected spending control:** review estimated cost and obtain individual approval before each agent or CI run; configure hard limits where supported. No assumption that estimates or per-run inference caps bound total cost.

## Candidate pilot and delivery flow

1. Inventory the current remediation branch and verify existing artifacts, actual blockers and relevant GitHub features/entitlements. Reconcile documentation with source.
2. **User-selected scope:** demonstrate CPU-friendly FastAPI health plus deterministic mock generation with meaningful tests, then expand toward full remediation. API and tests come first; lightweight Compose is the next increment, not a pilot dependency. Mock mode must be explicitly enabled and responses clearly identified as mock. Keep the pilot local-only with fail-closed authentication; missing API key configuration must prevent startup with a clear error. Make no production-readiness claim. Specify remaining acceptance criteria and exclude GPU/RAG/production claims from this initial slice.
3. Define roles, review boundaries and policy enforcement; propose epics and issue-sized dependency graph without automatically writing to GitHub.
4. After explicit implementation approval, create the requested branch from the confirmed remediation commit, preserve the original prompt/research, and add the agreed minimal agent profiles and supporting guidance.
5. Execute a controlled sample: planning proposal -> human-approved handoff -> developer proposal/PR after approval -> separately approved independent tests/security review -> CI evidence -> human merge decision. Obtain approval for every handoff and GitHub change. Work in parallel only for genuinely independent tasks; establish revision-aware handoffs and a conflict policy.
6. Compare accepted outcome, total cost, time, human interventions, escaped defects, test quality and rework with a reasonable baseline. Gate expansion on evidence, not arbitrary agent counts.
7. Evaluate long-term orchestration with durable task states, event provenance, idempotency, retries/timeouts, crash recovery, concurrency control, branch isolation, observability, spend limits, cancellation and approvals. Prototype one integration before making platform commitments.

## Security and operations considerations

- Untrusted issues, comments, retrieved content, and MCP responses are prompt-injection surfaces; constrain tools, identity, network egress, runner credentials and trust boundaries. Prompt wording alone is not enforcement.
- Verify actual per-operation approval enforcement for each selected cloud surface before dispatch. Copilot cloud agent can execute tools and push to its task branch autonomously; approving a session is not equivalent to approving every later write or command. **User-selected:** if the surface cannot enforce the chosen gates, pause and use an alternative that enforces them. Do not claim compliance or proceed with unrestricted execution.
- Candidate feasibility check: inspect whether an interactive cloud session supports manual permission mode for the selected client, whether saved approvals/preallowed tools bypass prompts, and whether GitHub writes, branch pushes and runtime commands are independently gated. Assisted permissions may auto-approve requests and do not satisfy the selected human-approval requirement by themselves. Do not claim manual mode governs a side effect until observed and verified in the specific environment. Check without running tests, changing settings, or performing writes until each exact action is separately approved.
- **User-selected:** investigate an interactive Copilot CLI cloud-sandbox session before falling back to local CLI. GitHub documents `copilot --cloud` as interactive only, incompatible with `-p` and `-i`; cloud sandboxes differ from Actions-based sessions and cannot use Actions-only setup steps. Availability and effective manual-approval behavior for this account, profile discovery, branch pushes and each action remain unverified. No session may start without individual approval and a cost/side-effect estimate.
- Separately approved feasibility sequence: (1) check account availability, session startup side effects, effective billing and budget without exposing credentials; (2) propose an exact launch command and get approval before starting a session; (3) inspect effective permission mode, saved grants and inherited instructions without modifying settings or running tasks; (4) design individually approved, bounded permission checks, with no external GitHub write or deployment unless that exact action is approved; (5) report evidence per action and stop the session using an approved operation. Check discovery later, once draft artifacts exist. Do not equate ordinary read-only inspection with proof that risky actions will prompt. If no safe way to verify a control exists, mark it unverified and pause.
- **User-selected:** the eventual check may plan an isolated GitHub write probe on a dedicated test branch in this repository. This is planning consent only, not permission to execute a write, create a branch, or clean up. Before any such probe, identify the exact target, identity and permissions, expected effect if automatically executed, workflow triggers, cost, rollback and cleanup; obtain separate approval for every resulting GitHub change and cleanup action. Do not use production resources, deployments or secrets. Check that the selected branch is genuinely isolated and that branch creation and pushes cannot accidentally trigger unacceptable automation; if not, stop and mark the control unverified. Distinguish testing a prompt/denial from observing an actual write and do not infer coverage for other tool paths.
- GitHub currently publishes small-sandbox pricing of $0.000024 per vCPU-second and $0.000003 per GiB-second: 2 vCPU/8 GiB is approximately $0.2592 per running hour before included compute and excluding stopped snapshot storage and any separately billed model usage. Repository owner is billed; storage persists until deletion. Cloud-sandbox product/SKU budgets with “Stop usage” enabled are separate from AI-credits budgets; verify availability and account settings before relying on a cap. Rates and account-specific entitlements must be rechecked.
- GitHub's custom-agent creation guide tells users to merge profiles into the default branch for dropdown discovery, while its reference describes resolving an assigned profile's version by repository and branch. These statements do not prove feature-branch-only dropdown discovery: check the exact surface and report results separately. Project skills are documented as cloud-compatible, but discovery of branch-only generated skills on the chosen surface also requires verification.
- Review every generated or adopted skill's `allowed-tools` field: GitHub documents that it can pre-approve tools, including shell, bypassing confirmations; existing CLI approvals may also do so. Reject unexpected preapprovals and check permissions in force. GitHub documents that CLI can add default tools to a restricted custom-agent tool list, with `strict-tools-list` affecting delegated subagents but not selected main-session agents; do not assume profile `tools` alone is enforcement.
- **User-approved fallback to consider if cloud enforcement is inadequate:** interactive local Copilot CLI with manual permission mode and one-time approvals, after verifying startup flags, existing persistent grants, MCP/GitHub write behavior and all relevant actions. Obtain approval for each action. This is a local interactive client, not automatically equivalent to independent cloud agents.
- Prefer read/search-only planner and security reviewer, and give the developer/tester only task-required tools and paths; test execution needs separate approval. Tool restrictions are coarse and cannot alone enforce per-path or per-command policy.
- GitHub says agent-authored PR workflows are blocked pending a write user's approval by default, but this can be configured otherwise; verify the repository setting. Cloud-agent PR changes, setup steps, and other events can have different triggers. Review branch protection/rulesets and available permissions without assuming they exist or can be enabled on this plan.
- Avoid granting agent access to live credentials. Agent secrets are exposed to agent processes, except MCP-specific secrets scoped as documented; Actions secrets are distinct. Use approved test-only runtime secrets, never checked-in real values or secret-bearing logs.
- GitHub documents that its cloud-agent firewall does not cover all MCP server processes or setup steps and is not comprehensive. Do not equate the allowlist with a complete exfiltration boundary; minimize configured MCP tools and network access.
- Prefer short-lived least-privilege credentials, protected branches, human-reviewed PRs and isolated ephemeral environments. Specify permitted operations, evidence retention and secret redaction.
- Preserve explicit approval before any CLI/API action where required; separate file edits from tests, containers, infrastructure changes and deployment. No automated deploys, cluster mutations, secrets creation, merges or paid GPU provisioning without explicit approval.
- Copilot cloud agent availability, tool capabilities, shared branch behavior, isolation, default-branch profile discovery, licensing, per-run costs and GitHub Actions integration must be checked in the actual account/environment.
- Default-branch profile availability may complicate a branch-only pilot; validate a supported testing approach before depending on profiles being selectable.
- GitHub's documented setup says to merge a profile into the default branch before it appears in the cloud-agent selector. Do not promise feature-branch profile selection or merge early without approval. **User-selected fallback:** use manually supplied specialist instructions until an approved profile merge is possible if branch-only selection is unavailable.
- The nested Project 103 CI example includes package publishing and a Kubernetes deploy job. Never activate or move it wholesale: review working directories, dependencies, permissions, triggers and deployment side effects, and design only the approved CPU test checks.
- A push or PR may itself trigger existing GitHub Actions. Identify and disclose resulting workflows and side effects before requesting approval for any GitHub change.
- Proposed pilot CI must not start tests without separate approval. Validate trigger and approval behavior on the target branch and repository settings before enabling a workflow; no assumption that a PR gate covers every event.

## Research references

- [GitHub custom agents](https://docs.github.com/en/copilot/concepts/customizations/custom-agents)
- [Creating custom agents for Copilot cloud agent](https://docs.github.com/copilot/how-tos/use-copilot-agents/coding-agent/create-custom-agents)
- [GitHub delegation and parallelism](https://docs.github.com/en/copilot/concepts/agent-capabilities/choosing-and-delegating-agent-work/delegating-and-parallelizing-work-with-agents)
- [GitHub coding agent limitations](https://docs.github.com/copilot/concepts/agents/coding-agent)
- [GitHub cloud environment guardrails](https://docs.github.com/en/enterprise-cloud@latest/copilot/tutorials/cloud-agent/build-guardrails)
- [Cloud agent risks and pull-request restrictions](https://docs.github.com/copilot/concepts/agents/coding-agent/risks-and-mitigations)
- [Custom-agent configuration and supported tools](https://docs.github.com/en/copilot/reference/custom-agents-configuration)
- [Copilot CLI tool permissions](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/allowing-tools)
- [Cloud sandboxes](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-sandboxes)
- [Cloud-sandbox billing and budgets](https://docs.github.com/en/billing/concepts/product-billing/cloud-and-local-sandboxes)
- [Adding agent skills and pre-approved tools](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills)
- [CLI custom agent tool restrictions](https://docs.github.com/en/enterprise-cloud@latest/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli)
- [Assisted versus manual permissions](https://docs.github.com/en/enterprise-cloud@latest/copilot/concepts/customizations/allowing-safe-commands)
- [GitHub agent firewall scope](https://docs.github.com/copilot/how-tos/use-copilot-agents/coding-agent/customize-the-agent-firewall)
- [Agent secrets and variables](https://docs.github.com/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/configure-secrets-and-variables)
- [GitHub Agentic Workflows](https://docs.github.com/copilot/concepts/agents/about-github-agentic-workflows)
- [OpenHands SDK overview](https://docs.openhands.dev/sdk/arch/overview)
- [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) and [persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- [Microsoft Agent Framework migration from AutoGen](https://learn.microsoft.com/en-us/agent-framework/migration-guide/from-autogen/)
- [CrewAI human-in-the-loop options](https://docs.crewai.com/v1.15.48/en/learn/human-in-the-loop)

## Open decisions for iterative discussion

These are historical discussion prompts. Decisions recorded elsewhere in this document take precedence; do not reopen them without reason.

- Which portability requirements should influence agent contracts, despite the GitHub-native first phase?
- What are the exact health, mock-generation, authentication error and test acceptance criteria? GPU/RAG/Kubernetes work can follow the initial demonstration unless explicitly included.
- Which agent roles and human approval points are required first?
- Are there further constraints on the approved branch and documentation structure?
- What GitHub plan, allowances and permitted execution environment are available, and which hard spending limits can actually be enforced?
- How should sprint planning map to existing tracker versus GitHub issues/projects, and when may agents write to them?

## Todos

1. Refine platform choice and intended autonomy with the user.
2. Confirm pilot scope, boundaries, approval gates and success metrics.
3. Validate current Project 103 state and account/platform prerequisites.
4. Produce the agreed implementation design, role contracts and staged backlog.
5. After approval, create the branch and persist the prompt and research.
6. Implement and evaluate the approved pilot, with runtime actions separately approved.
