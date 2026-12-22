# Multi-agent development handoff

This branch preserves the [original request](original-request.md) and the [approved direction, detailed plan, research, and links](plan-and-research.md). The first milestone is not yet implemented.

## Agreed first milestone

1. Verify interactive cloud approval controls before setup. If controls cannot be verified, pause and consider the previously discussed local CLI fallback.
2. Set up reviewed Spec Kit core, provisionally pinned to v1.5.1, and draft separate specifications for the agent workflow and Project 103's CPU-only mock API.
3. Prepare four repository-wide profiles: planner, Python/FastAPI developer, tester, and security reviewer. Check cloud discovery after the draft profiles and skills exist.
4. Evaluate the milestone with the user before conducting role demonstrations or implementing the API.

The user must approve each agent handoff and GitHub change. Commands, installation, cloud sessions, tests, and other runtime actions require the applicable separate approvals in `.github/copilot-instructions.md`. A tool list, constitution, or prompt alone is not proof of enforcement.

## Resume point

- Base: `feature/k8s-remediation-docs` at `d11ada5169e67720178ea54f2af525a18ad72722`.
- No cloud feasibility session, Spec Kit installation, agent profile, API implementation, or test run has been performed.
- The user reported that cloud-sandbox **Stop usage** is enabled. Account-specific budget scope, remaining included usage, and all permission controls remain unverified here.
- Local Copilot CLI reports version 1.0.128. `--cloud` is absent from its help; a parsing probe suggests the option is recognized, but no session was started and cloud support is unverified.
- This environment had no interactive desktop terminal available for the proposed cloud check. Agree with the user on a suitable interactive client and separately approve its exact startup action, estimated costs, and side effects.
- Inspect effective permissions and existing grants; do not assume manual approval for actions already allowed. Check branch-specific skill and profile discovery later, after artifacts exist. A dedicated test branch may be considered for an isolated GitHub write probe only after separately approving its exact action, triggers, and cleanup.
- Before future GitHub writes, inspect applicable workflow triggers and obtain specific approval. The workflows inspected on the base trigger on pushes to `main`, pull requests targeting `main` or `development`, or matching Project 101 image tags; this is not proof that other external automations cannot run.
