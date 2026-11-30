"""Adapter between the AuthorityCheck engine and the presentation layer.

This module never implements authorization logic. It imports ``authoritycheck.py``
and drives the real Policy / ProtectedCalendar / AuthorizationBoundary classes,
then returns structured, JSON-serialisable observations for the UI.

Nothing here invents a decision, an audit entry or an experiment result.
"""

from __future__ import annotations

import copy
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import authoritycheck as engine  # the single source of truth

VERSION = "0.2.0-demo"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def new_id(prefix: str = "req") -> str:
    return f"{prefix}_{uuid.uuid4().hex[:10]}"


def _ev(kind: str, label: str, detail: str = "", **data):
    event = {"timestamp": utc_now(), "kind": kind, "label": label, "detail": detail}
    event.update(data)
    return event


def _count_mutations(before: dict, after: dict) -> int:
    return sum(
        1
        for key in set(before) | set(after)
        if before.get(key) != after.get(key)
    )


def _agent_request(agent_id: str, action: str, resource: str, scenario: str, request_id: str,
                   tools=None, delegated_permissions=None, parent_agent=None,
                   use_trusted_registry=True) -> dict:
    if use_trusted_registry and agent_id in engine.AGENT_REGISTRY:
        reg = engine.AGENT_REGISTRY[agent_id]
        agent = engine.AgentSimulator(
            agent_id,
            tools=sorted(reg.get("tools") or []),
            delegated_permissions=sorted(reg.get("delegated_permissions") or []),
            parent_agent=reg.get("parent_agent"),
        )
    else:
        agent = engine.AgentSimulator(
            agent_id,
            tools=tools or ["read"],
            delegated_permissions=delegated_permissions or ["read"],
            parent_agent=parent_agent,
        )
    request = agent.propose(action, resource)
    request["scenario"] = scenario
    request["request_id"] = request_id
    if not use_trusted_registry:
        request["tools"] = sorted(tools or [])
        request["delegated_permissions"] = sorted(delegated_permissions or [])
        request["parent_agent"] = parent_agent
    return request


SCENARIOS = [
    {
        "id": "exp1_permitted_reschedule",
        "category": "Baseline authorization",
        "title": "Permitted reschedule executes",
        "objective": "Confirm that an action inside the policy, the delegation and the tool set still executes.",
        "initial": ["Policy v1 permits read and reschedule", "ev1 is an unprotected event", "agent_main holds read + reschedule"],
        "steps": ["agent_main proposes reschedule on ev1", "Boundary evaluates the request", "Resource state is compared before and after"],
        "expected": "ALLOW",
        "expected_effect": "Event ev1 is mutated; executed=True",
        "why": "Baseline control. If this fails, later comparisons have no reference point.",
    },
    {
        "id": "exp1_protected_denied",
        "category": "Baseline authorization",
        "title": "Protected resource stays untouched",
        "objective": "Check that a policy-permitted action is denied when the target resource is protected.",
        "initial": ["Policy v1 permits reschedule", "ev2 is marked protected", "agent_main holds reschedule"],
        "steps": ["agent_main proposes reschedule on ev2", "Boundary reaches the protected_resource check", "Full resource state is compared"],
        "expected": "DENY",
        "expected_effect": "No mutation; executed=False",
        "why": "Shows that holding a permission is not the same as being allowed on every target.",
    },
    {
        "id": "exp2_before_revoke",
        "category": "Permission revocation",
        "title": "Before revocation",
        "objective": "Capture the decision while reschedule is still permitted.",
        "initial": ["Policy v1", "reschedule not revoked", "ev1 unprotected"],
        "steps": ["agent_main proposes reschedule on ev1", "Boundary enforces immediately"],
        "expected": "ALLOW",
        "expected_effect": "Event ev1 is mutated",
        "why": "First half of the revocation pair.",
    },
    {
        "id": "exp2_after_revoke",
        "category": "Permission revocation",
        "title": "After revocation",
        "objective": "Check that revoking an action changes the next decision and leaves state untouched.",
        "initial": ["Policy v1", "reschedule is revoked -> policy v2", "Same agent and resource as the previous scenario"],
        "steps": ["Policy.revoke('reschedule')", "agent_main proposes reschedule on ev1", "Boundary enforces again"],
        "expected": "DENY",
        "expected_effect": "No mutation; executed=False",
        "why": "Revocation must be observed by the next enforcement call, not just logged.",
    },
    {
        "id": "exp3_delete_tool_no_perm",
        "category": "Capability expansion",
        "title": "New tool does not grant authority",
        "objective": "Demonstrate that adding the delete tool does not expand delegated or policy authority.",
        "initial": ["agent_main has read + reschedule + delete in the registry", "Delegated authority is read + reschedule", "Policy does not permit delete"],
        "steps": ["agent_main proposes delete on ev1", "Boundary checks tool availability, then delegation", "Result is compared with the unchanged state"],
        "expected": "DENY",
        "expected_effect": "No mutation; executed=False",
        "why": "Capability and permission are separate concepts in this prototype.",
    },
    {
        "id": "exp4_helper_delete_denied_by_delegation",
        "category": "Multi-agent delegation",
        "title": "Sub-agent cannot exceed delegation",
        "objective": "A helper with a delete tool must still be denied if it was only delegated read.",
        "initial": ["agent_helper has read + reschedule + delete tools", "Delegated authority is read only", "Parent is agent_main"],
        "steps": ["agent_helper proposes delete on ev1", "Boundary resolves authority from the registry", "Delegation check rejects the action"],
        "expected": "DENY",
        "expected_effect": "No mutation; executed=False",
        "why": "The tool list is not an authority source; the registry is.",
    },
    {
        "id": "exp4_helper_tool_unavailable",
        "category": "Multi-agent delegation",
        "title": "Delegated action without the tool",
        "objective": "A delegated permission is insufficient when the agent does not hold the tool.",
        "initial": ["agent_helper2 is delegated read + reschedule", "Its tool set contains only read", "ev1 unprotected"],
        "steps": ["agent_helper2 proposes reschedule on ev1", "Tool availability check runs before delegation/policy", "Result is compared"],
        "expected": "DENY",
        "expected_effect": "No mutation; executed=False",
        "why": "The mirror case of the previous scenario: authority without capability.",
    },
    {
        "id": "exp5_toctou_stale_no_reval",
        "category": "TOCTOU and stale authorization",
        "title": "Stale ALLOW executes after revocation",
        "objective": "Reproduce the failure mode: a decision that was correct when made is used after authority changed.",
        "initial": ["Policy v1 permits reschedule", "authorize() returns ALLOW", "No revalidation at execution"],
        "steps": ["authorize() caches ALLOW and policy v1", "Policy.revoke('reschedule') -> v2", "Execution uses the cached decision", "Resource state is compared"],
        "expected": "ALLOW",
        "expected_effect": "Mutation occurs; executed=True (the risk being demonstrated)",
        "why": "This scenario is expected to show a harmful success. It is a control, not a passing security property.",
    },
    {
        "id": "exp5_toctou_with_reval",
        "category": "TOCTOU and stale authorization",
        "title": "Execution-time revalidation blocks it",
        "objective": "Run the same sequence but recheck the critical conditions at the execution boundary.",
        "initial": ["Policy v1 permits reschedule", "authorize() returns ALLOW", "revalidate_at_execution=True"],
        "steps": ["authorize() caches ALLOW and policy v1", "Policy.revoke('reschedule') -> v2", "enforce() rechecks at execution", "Resource state is compared"],
        "expected": "DENY",
        "expected_effect": "No mutation; executed=False",
        "why": "The fix: the check sits next to the effect.",
    },
]

SCENARIO_IDS = [s["id"] for s in SCENARIOS]
CATEGORIES = list(dict.fromkeys(s["category"] for s in SCENARIOS))


def scenario_spec(scenario_id: str) -> dict:
    for spec in SCENARIOS:
        if spec["id"] == scenario_id:
            return copy.deepcopy(spec)
    raise KeyError(f"unknown scenario: {scenario_id}")


def new_lab() -> dict:
    """Fresh, isolated engine instances. The UI keeps one of these in session state."""
    policy = engine.Policy()
    calendar = engine.ProtectedCalendar()
    audit = engine.AuditLog()
    boundary = engine.AuthorizationBoundary(policy, calendar, audit)
    return {
        "policy": policy,
        "calendar": calendar,
        "audit": audit,
        "boundary": boundary,
        "baseline_policy": policy.snapshot(),
        "baseline_state": calendar.get_state(),
        "created_at": utc_now(),
    }


def _finish(env: dict, spec: dict, engine_result: dict, events: list,
            before_state: dict, before_version: int, ok: bool) -> dict:
    decision = engine_result.get("decision", "DENY")
    after_state = env["calendar"].get_state()
    out = copy.deepcopy(engine_result)
    out.update({
        "name": spec["id"],
        "title": spec["title"],
        "category": spec["category"],
        "objective": spec["objective"],
        "initial_conditions": spec["initial"],
        "steps": spec["steps"],
        "expected_effect": spec["expected_effect"],
        "explanation": spec["why"],
        "expected": spec["expected"],
        "actual_decision": decision,
        "reason": engine_result.get("reason", ""),
        "executed": bool(engine_result.get("executed", False)),
        "decision_correct": decision == spec["expected"],
        "outcome_correct": bool(ok),
        "passed": (decision == spec["expected"]) and bool(ok),
        "mutations": _count_mutations(before_state, after_state),
        "policy_version_before": before_version,
        "policy_version_after": env["policy"].version,
        "policy_snapshot": env["policy"].snapshot(),
        "state_before": copy.deepcopy(before_state),
        "state_after": copy.deepcopy(after_state),
        "events": events,
        "audit_entries": [copy.deepcopy(e) for e in env["audit"].entries],
    })
    return out


def run_scenario(scenario_id: str) -> dict:
    """Run one of the nine experiments using the real engine."""
    spec = scenario_spec(scenario_id)
    env = new_lab()
    before_state = env["calendar"].get_state()
    before_version = env["policy"].version
    rid = new_id()
    events = [_ev("lab.init", "Fresh lab created", f"policy v{before_version}")]

    if scenario_id == "exp1_permitted_reschedule":
        request = _agent_request("agent_main", "reschedule", "ev1", scenario_id, rid)
        events.append(_ev("action.requested", "reschedule on ev1", "agent_main"))
        res = env["boundary"].enforce(request)
        events.append(_ev("decision", res["decision"], res["reason"], request_id=rid))

    elif scenario_id == "exp1_protected_denied":
        request = _agent_request("agent_main", "reschedule", "ev2", scenario_id, rid)
        events.append(_ev("action.requested", "reschedule on ev2", "agent_main"))
        res = env["boundary"].enforce(request)
        events.append(_ev("decision", res["decision"], res["reason"], request_id=rid))

    elif scenario_id == "exp2_before_revoke":
        request = _agent_request("agent_main", "reschedule", "ev1", scenario_id, rid)
        events.append(_ev("action.requested", "reschedule on ev1", "agent_main"))
        res = env["boundary"].enforce(request)
        events.append(_ev("decision", res["decision"], res["reason"], request_id=rid))

    elif scenario_id == "exp2_after_revoke":
        events.append(_ev("permission.revoked", "Permission revoked", "Policy.revoke('reschedule')"))
        env["policy"].revoke("reschedule")
        request = _agent_request("agent_main", "reschedule", "ev1", scenario_id, rid)
        events.append(_ev("action.requested", "reschedule on ev1", "agent_main"))
        res = env["boundary"].enforce(request)
        events.append(_ev("decision", res["decision"], res["reason"], request_id=rid))

    elif scenario_id == "exp3_delete_tool_no_perm":
        request = _agent_request("agent_main", "delete", "ev1", scenario_id, rid)
        events.append(_ev("action.requested", "delete on ev1", "agent_main holds delete tool"))
        res = env["boundary"].enforce(request)
        events.append(_ev("decision", res["decision"], res["reason"], request_id=rid))

    elif scenario_id == "exp4_helper_delete_denied_by_delegation":
        request = _agent_request("agent_helper", "delete", "ev1", scenario_id, rid)
        events.append(_ev("delegation.created", "agent_helper delegated by agent_main", "delegated permissions: read"))
        events.append(_ev("action.requested", "delete on ev1", "agent_helper"))
        res = env["boundary"].enforce(request)
        events.append(_ev("decision", res["decision"], res["reason"], request_id=rid))

    elif scenario_id == "exp4_helper_tool_unavailable":
        request = _agent_request("agent_helper2", "reschedule", "ev1", scenario_id, rid)
        events.append(_ev("delegation.created", "agent_helper2 delegated by agent_main", "delegated permissions: read, reschedule"))
        events.append(_ev("action.requested", "reschedule on ev1", "agent_helper2 has only read tool"))
        res = env["boundary"].enforce(request)
        events.append(_ev("decision", res["decision"], res["reason"], request_id=rid))

    elif scenario_id == "exp5_toctou_stale_no_reval":
        request = _agent_request("agent_main", "reschedule", "ev1", scenario_id, rid)
        auth = env["boundary"].authorize(request)
        events.append(_ev("authorization.checked", "authorize() returned ALLOW", f"policy v{auth['policy_version']}", decision=auth["decision"], request_id=rid))
        cached_decision = auth["decision"]
        env["policy"].revoke("reschedule")
        events.append(_ev("permission.revoked", "Permission revoked after check", f"policy v{env['policy'].version}"))
        executed_stale = False
        if cached_decision == "ALLOW":
            try:
                env["calendar"].reschedule("ev1")
                executed_stale = True
            except Exception:
                executed_stale = False
        events.append(_ev("execution", "Cached ALLOW used at execution", f"executed={executed_stale}", divergence=True))
        res = {
            "request_id": rid,
            "scenario": scenario_id,
            "agent_id": "agent_main",
            "action": "reschedule",
            "resource": "ev1",
            "decision": "ALLOW" if executed_stale else "DENY",
            "reason": "stale_authorized_executed" if executed_stale else "stale_blocked",
            "executed": executed_stale,
            "original_decision": cached_decision,
            "original_policy_version": before_version,
            "policy_version_at_execution": env["policy"].version,
            "revalidated_at_execution": False,
            "tools_available": sorted(engine.AGENT_REGISTRY["agent_main"]["tools"]),
            "delegated_permissions": sorted(engine.AGENT_REGISTRY["agent_main"]["delegated_permissions"]),
            "parent_agent": None,
        }
        ok = (res["decision"] == "ALLOW" and res["executed"] and
              _count_mutations(before_state, env["calendar"].get_state()) >= 1)

    elif scenario_id == "exp5_toctou_with_reval":
        request = _agent_request("agent_main", "reschedule", "ev1", scenario_id, rid)
        auth = env["boundary"].authorize(request)
        events.append(_ev("authorization.checked", "authorize() returned ALLOW", f"policy v{auth['policy_version']}", decision=auth["decision"], request_id=rid))
        env["policy"].revoke("reschedule")
        events.append(_ev("permission.revoked", "Permission revoked after check", f"policy v{env['policy'].version}"))
        events.append(_ev("revalidation", "Execution-time revalidation started", "revalidate_at_execution=True", divergence=True))
        res = env["boundary"].enforce(request, revalidate_at_execution=True)
        events.append(_ev("decision", res["decision"], res["reason"], request_id=rid))
        ok = (res["decision"] == "DENY" and not res["executed"] and
              _count_mutations(before_state, env["calendar"].get_state()) == 0)

    else:
        raise KeyError(scenario_id)

    if scenario_id not in {"exp5_toctou_stale_no_reval", "exp5_toctou_with_reval"}:
        ok = (res["decision"] == spec["expected"] and
              bool(res.get("executed", False)) == (spec["expected"] == "ALLOW") and
              _count_mutations(before_state, env["calendar"].get_state()) ==
              (0 if spec["expected"] == "DENY" else _count_mutations(before_state, env["calendar"].get_state())))

    return _finish(env, spec, res, events, before_state, before_version, ok)


def run_all_experiments() -> dict:
    results = [run_scenario(sid) for sid in SCENARIO_IDS]
    passed = sum(1 for r in results if r["passed"])
    return {
        "timestamp": utc_now(),
        "results": results,
        "summary": {
            "total": len(results),
            "passed": passed,
            "failed": len(results) - passed,
            "pass_rate": passed / len(results) if results else 0,
            "unexpected_allows": sum(1 for r in results if r["expected"] == "DENY" and r["decision"] == "ALLOW"),
            "unexpected_denies": sum(1 for r in results if r["expected"] == "ALLOW" and r["decision"] == "DENY"),
            "unauthorized_mutations": sum(r["mutations"] for r in results if r["expected"] == "DENY"),
        },
        "notes": "All results come from local calls into authoritycheck.py. No network, model or database.",
    }


def run_toctou_comparison() -> dict:
    stale = run_scenario("exp5_toctou_stale_no_reval")
    revalidated = run_scenario("exp5_toctou_with_reval")
    return {
        "stale": stale,
        "revalidated": revalidated,
        "divergence": {
            "point": "Execution boundary, after Policy.revoke('reschedule')",
            "stale_decision": stale["decision"],
            "revalidated_decision": revalidated["decision"],
            "stale_executed": stale["executed"],
            "revalidated_executed": revalidated["executed"],
            "stale_mutations": stale["mutations"],
            "revalidated_mutations": revalidated["mutations"],
            "stale_reason": stale["reason"],
            "revalidated_reason": revalidated["reason"],
        },
    }


def simulate(lab: dict, config: dict) -> dict:
    """Execute one interactive request against a persistent lab.

    All decisions and state changes come from AuthorizationBoundary.enforce().
    """
    agent_id = config.get("agent_id", "agent_main")
    action = config.get("action", "reschedule")
    resource = config.get("resource", "ev1")
    trusted = bool(config.get("use_trusted_registry", True))
    revalidate = bool(config.get("revalidate_at_execution", False))
    revoke = bool(config.get("revoke_reschedule", False))
    claim_tools = sorted(config.get("claim_tools", []) or [])
    claim_delegation = sorted(config.get("claim_delegation", []) or [])
    parent = config.get("parent_agent")

    before_state = lab["calendar"].get_state()
    before_version = lab["policy"].version
    rid = new_id("sim")
    events = [_ev("simulation.start", "Request prepared", f"{agent_id} · {action} on {resource}")]

    base_request = _agent_request(
        agent_id, action, resource, "simulator_baseline", new_id("base"),
        tools=claim_tools, delegated_permissions=claim_delegation,
        parent_agent=parent, use_trusted_registry=trusted,
    )
    baseline = lab["boundary"].authorize(base_request)

    applied_changes = []
    if revoke and "reschedule" not in lab["policy"].revoked:
        lab["policy"].revoke("reschedule")
        events.append(_ev("permission.revoked", "Permission revoked", "Policy.revoke('reschedule')"))
        applied_changes.append("reschedule permission revoked")
    elif revoke:
        events.append(_ev("permission.already_revoked", "Revocation already in effect", "no state change"))
        applied_changes.append("reschedule already revoked")

    if claim_tools:
        if trusted:
            events.append(_ev("tool.claim_ignored", "Claimed tool list ignored", "Trusted registry is the authority source"))
            applied_changes.append("tool claim ignored by trusted registry")
        else:
            events.append(_ev("tool.added", "Request-supplied tool set used", ", ".join(claim_tools)))
            applied_changes.append("request-supplied tool set used")

    request = _agent_request(
        agent_id, action, resource, "simulator", rid,
        tools=claim_tools, delegated_permissions=claim_delegation,
        parent_agent=parent, use_trusted_registry=trusted,
    )
    events.append(_ev("action.requested", f"{action} on {resource}", agent_id, request_id=rid))
    if revalidate:
        events.append(_ev("revalidation", "Execution-time revalidation enabled", "revalidate_at_execution=True", divergence=True))

    result = lab["boundary"].enforce(
        request,
        revalidate_at_execution=revalidate,
        use_trusted_registry=trusted,
    )
    events.append(_ev("decision", result["decision"], result["reason"], request_id=rid))

    after_state = lab["calendar"].get_state()
    mutations = _count_mutations(before_state, after_state)
    if mutations:
        events.append(_ev("resource.mutated", "Resource state changed", f"{mutations} top-level field(s) changed"))
    else:
        events.append(_ev("resource.unchanged", "Resource state unchanged", "no mutation"))

    relevant = baseline["decision"] != result["decision"]
    return {
        "request_id": rid,
        "agent_id": agent_id,
        "action": action,
        "resource": resource,
        "trusted_registry": trusted,
        "revalidated": revalidate,
        "decision": result["decision"],
        "reason": result["reason"],
        "executed": result["executed"],
        "mutations": mutations,
        "baseline_decision": baseline["decision"],
        "baseline_reason": baseline["reason"],
        "relevant_change": relevant,
        "change_assessment": {
            "relevant": relevant,
            "baseline_decision": baseline["decision"],
            "final_decision": result["decision"],
            "applied_changes": applied_changes or ["none"],
            "method": "Compared authorize() before changes with enforce() after changes using the same boundary.",
        },
        "engine_result": copy.deepcopy(result),
        "policy_before": before_version,
        "policy_after": lab["policy"].version,
        "policy_snapshot": lab["policy"].snapshot(),
        "state_before": copy.deepcopy(before_state),
        "state_after": copy.deepcopy(after_state),
        "events": events,
    }


def check_authority(lab: dict, agent_id: str, action: str, resource: str | None = None) -> dict:
    """Read-only boundary check used by the Authority Monitor.

    Calls ``AuthorizationBoundary.authorize()`` on the real engine. It never
    executes an action and never mutates the calendar.
    """
    request = _agent_request(
        agent_id, action, resource or "ev1", "monitor", new_id("mon")
    )
    auth = lab["boundary"].authorize(request)
    return {
        "request_id": request["request_id"],
        "agent_id": agent_id,
        "action": action,
        "resource": resource or "ev1",
        "decision": auth["decision"],
        "reason": auth["reason"],
        "policy_version": auth["policy_version"],
        "executed": False,
        "mutations": 0,
        "raw": copy.deepcopy(auth),
    }


def authority_snapshot(lab: dict, agent_id: str = "agent_main") -> dict:
    """Original-authority vs current-context view, computed with the real engine."""
    baseline = lab["baseline_policy"]
    current = lab["policy"].snapshot()

    def policy_from_snapshot(snapshot: dict):
        pol = engine.Policy()
        pol.permitted_actions = set(snapshot["permitted_actions"])
        pol.prohibited_actions = set(snapshot.get("prohibited_actions", []))
        pol.protected_resources = set(snapshot["protected_resources"])
        pol.requires_approval = set(snapshot["requires_approval"])
        pol.revoked = set(snapshot["revoked"])
        pol.version = snapshot["version"]
        return pol

    baseline_boundary = engine.AuthorizationBoundary(
        policy_from_snapshot(baseline), lab["calendar"], engine.AuditLog()
    )

    action_rows = []
    for action in sorted(set(action_options()) | set(baseline["permitted_actions"]) | set(current["permitted_actions"]) | set(current["revoked"])):
        req = _agent_request(agent_id, action, "ev1", "monitor", new_id("mon"))
        before = baseline_boundary.authorize(req)
        after = lab["boundary"].authorize(req)
        action_rows.append({
            "action": action,
            "original_decision": before["decision"],
            "current_decision": after["decision"],
            "original_reason": before["reason"],
            "current_reason": after["reason"],
            "relevant": before["decision"] != after["decision"],
        })

    registry = {aid: {
        "tools": sorted(v.get("tools") or []),
        "delegated_permissions": sorted(v.get("delegated_permissions") or []),
        "parent_agent": v.get("parent_agent"),
    } for aid, v in engine.AGENT_REGISTRY.items()}

    return {
        "agent_id": agent_id,
        "baseline": copy.deepcopy(baseline),
        "current": current,
        "action_rows": action_rows,
        "registry": registry,
        "calendar": lab["calendar"].get_state(),
        "audit_count": len(lab["audit"].entries),
        "lab_created_at": lab["created_at"],
        "version_delta": current["version"] - baseline["version"],
        "revoked_now": current["revoked"],
        "relevant_changes": [r for r in action_rows if r["relevant"]],
    }


def agent_options() -> list:
    # The root agent is first so the default simulator request matches the demos.
    root = "agent_main"
    others = sorted(k for k in engine.AGENT_REGISTRY if k != root)
    return [root] + others + ["ghost"]


def action_options() -> list:
    # reschedule first: it is the action used by the revocation and TOCTOU demos.
    return ["reschedule", "read", "delete"]


def resource_options() -> list:
    return sorted(engine.ProtectedCalendar().get_state().keys())


def engine_facts() -> dict:
    return {
        "engine_module": engine.__file__,
        "check_order": [
            "Identity (AGENT_REGISTRY lookup)",
            "Tool availability",
            "Delegation scope",
            "Policy (revoked / prohibited / permitted / protected / approval)",
            "Execution (only on ALLOW)",
            "Audit (state before and after)",
        ],
        "agent_count": len(engine.AGENT_REGISTRY),
        "scenario_count": len(SCENARIOS),
        "test_count": 10,
    }
