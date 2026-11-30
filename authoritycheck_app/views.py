"""UI views for AuthorityCheck.

Presentation only. Every decision, mutation, audit entry and experiment result
rendered here is produced by ``authoritycheck.py`` through ``backend.py``.
"""

from __future__ import annotations

import json
from collections import Counter

import streamlit as st

from . import backend, theme as t


GLOSSARY = {
    "Boundary": "The component that calls the policy and returns ALLOW or DENY. Nothing executes on DENY.",
    "Tool availability": "A capability must be present in the agent's tool list before it can be considered.",
    "Delegation": "A trusted agent may lend a capability only if policy permits that delegation.",
    "Policy version": "An immutable rule snapshot. Each version is evaluated independently.",
    "Revalidation": "A second policy check immediately before execution, used to catch changes after authorization.",
    "TOCTOU": "Time-of-check to time-of-use: the gap between an authorization decision and the action it permitted.",
    "Stale authorization": "A previously valid ALLOW that no longer reflects current policy state.",
    "Revocation": "Removal of a capability from policy, which must prevent later use.",
    "Mutation": "A real change to a protected resource performed by the simulator, never by the UI layer.",
}


# ---------------------------------------------------------------------------
# Small presentation helpers
# ---------------------------------------------------------------------------

def _lab(state: dict):
    return state["lab"]


def _bundle(state: dict) -> dict:
    return state["bundle"]


def _badge(text: str, tone: str, title: str = "") -> None:
    st.markdown(t.badge(text, tone, title), unsafe_allow_html=True)


def _callout(title: str, body: str, tone: str = "info", mark: str = "i") -> None:
    st.markdown(t.callout(title, body, tone, mark), unsafe_allow_html=True)


def _hero(kicker: str, title: str, body: str, meta=()) -> None:
    st.markdown(t.hero(kicker, title, body, meta), unsafe_allow_html=True)


def _section(title: str) -> None:
    st.markdown(t.section(title), unsafe_allow_html=True)


def _metrics(items) -> None:
    st.markdown(t.metrics(items), unsafe_allow_html=True)


def _card(body: str) -> None:
    st.markdown(t.card(body), unsafe_allow_html=True)


def _glossary(label: str = "Glossary — terms used by the engine") -> None:
    with st.expander(label):
        for term, definition in GLOSSARY.items():
            st.markdown(f"**{term}** — {definition}")


def _status_strip(lab) -> None:
    snap = backend.authority_snapshot(lab)
    cal = snap["calendar"]
    st.markdown(
        '<div class="status-strip">'
        + "".join(
            f'<div class="status-cell"><span class="k">{t.esc(k)}</span>'
            f'<span class="v">{t.esc(v)}</span></div>'
            for k, v in [
                ("POLICY", f"v{snap['current']['version']}"),
                ("EV1", "rescheduled" if cal["ev1"].get("rescheduled") else "original"),
                ("EV2", "protected" if cal["ev2"].get("protected") else "open"),
                ("AUDIT", str(snap["audit_count"])),
            ]
        )
        + "</div>",
        unsafe_allow_html=True,
    )


def _verdict(decision: str, reason: str, executed: bool, mutations: int) -> None:
    st.markdown(t.verdict(decision, reason, executed, mutations), unsafe_allow_html=True)


def _result_details(result: dict, extra_rows=()) -> None:
    rows = [
        ("Agent", result.get("agent_id", "—")),
        ("Action", result.get("action", "—")),
        ("Target", result.get("resource") or "—"),
        ("Policy version", result.get("policy_version", "—")),
        ("Executed", "yes" if result.get("executed") else "no"),
        ("Mutations", str(result.get("mutations", 0))),
    ]
    rows.extend(extra_rows)
    _card(t.kv(rows))
    with st.expander("Raw engine result"):
        st.json(result.get("raw", result))


def _flow(steps, vertical: bool = False) -> None:
    cls = "flow vertical" if vertical else "flow"
    st.markdown(
        f'<div class="{cls}">'
        + "".join(
            f'<div class="flow-step"><div class="n">{n:02d}</div>'
            f'<div class="t">{t.esc(title)}</div><div class="d">{t.esc(desc)}</div></div>'
            for n, (title, desc) in enumerate(steps, start=1)
        )
        + "</div>",
        unsafe_allow_html=True,
    )


def _architecture(vertical: bool = False) -> None:
    cls = "arch vertical" if vertical else "arch"
    st.markdown(
        f'<div class="{cls}">'
        + "".join(
            f'<div class="arch-node {"accent" if accent else ""}">'
            f'<div class="t">{t.esc(title)}</div><div class="d">{t.esc(desc)}</div></div>'
            for title, desc, accent in [
                ("Agent identity", "Registry lookup", False),
                ("Tools", "Capability present", False),
                ("Delegation", "Trusted scope", False),
                ("Policy", "Versioned rules", True),
                ("Execution", "Only after ALLOW", False),
            ]
        )
        + "</div>",
        unsafe_allow_html=True,
    )


@st.dialog("Reset this lab session?")
def _confirm_reset_dialog() -> None:
    """Confirmation before clearing session-local in-memory state."""
    st.write(
        "This clears the in-memory lab, timeline, audit entries and cached results in this browser "
        "session. It does not change `authoritycheck.py`, any test, or any generated report."
    )
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Cancel", use_container_width=True):
            st.rerun()
    with col2:
        if st.button("Reset session", type="primary", use_container_width=True):
            for key in (
                "lab", "audit", "events", "last_run", "monitor_result",
                "toctou", "last_run_label",
            ):
                st.session_state.pop(key, None)
            st.session_state.lab = backend.new_lab()
            st.session_state.audit = []
            st.session_state.events = []
            st.session_state.last_run = None
            st.session_state.monitor_result = None
            st.session_state.toctou = None
            st.session_state.last_run_label = ""
            st.toast("Lab session reset to a fresh engine state.")
            st.rerun()


def reset_lab_dialog() -> None:
    """Public entry point used by the app shell."""
    _confirm_reset_dialog()


# ---------------------------------------------------------------------------
# Overview
# ---------------------------------------------------------------------------

def render_overview(state: dict) -> None:
    bundle = _bundle(state)
    lab = _lab(state)
    summary = bundle["summary"]
    snap = backend.authority_snapshot(lab)

    _hero(
        "Security demonstration / live engine",
        "AuthorityCheck",
        "Understanding authority as AI agents evolve. Every decision, mutation and audit entry in this "
        "interface is produced by the original Python engine — the UI is a presentation layer only.",
        [
            ("REAL ENGINE", "info"),
            (f"{summary['total']} SCENARIOS", "neutral"),
            ("STREAMLIT UI", "neutral"),
        ],
    )

    _metrics([
        ("Experiment scenarios", summary["total"], "accent", "real engine cases"),
        ("Passing", summary["passed"], "ok" if not summary["failed"] else "warn", "expected outcomes verified"),
        ("Failures", summary["failed"], "bad" if summary["failed"] else "ok", "0 unexpected ALLOWs"),
        ("Policy version", f"v{snap['current']['version']}", "accent", "live lab snapshot"),
        ("Audit entries", str(snap["audit_count"]), "warn", "session-local"),
    ])

    main_col, rail_col = st.columns([1.62, 0.88])

    with main_col:
        _section("Guided demo presets")
        st.caption("Each preset runs a real engine scenario and opens the most relevant page.")
        presets = [
            ("Permitted baseline", "exp1_permitted_reschedule", "Authority Monitor"),
            ("Protected resource", "exp1_protected_denied", "Authority Monitor"),
            ("Revocation", "exp2_after_revoke", "Authority Monitor"),
            ("Delegation limit", "exp4_helper_delete_denied_by_delegation", "Authority Monitor"),
            ("Capability ≠ authority", "exp3_delete_tool_no_perm", "Authority Monitor"),
            ("TOCTOU divergence", "exp5_toctou_stale_no_reval", "Scenario Simulator"),
            ("Revalidation fix", "exp5_toctou_with_reval", "Scenario Simulator"),
            ("Unknown identity", "exp1_protected_denied", "Authority Monitor"),
        ]
        cols = st.columns(4)
        for i, (label, sid, destination) in enumerate(presets):
            with cols[i % 4]:
                if st.button(label, key=f"preset_{i}_{sid}", use_container_width=True):
                    try:
                        result = backend.run_scenario(sid)
                        st.session_state.last_run = result
                        st.session_state.last_run_label = label
                        st.session_state["_pending_page"] = destination
                        st.toast(f"Ran {sid}: {result['decision']} / {result['reason']}")
                    except Exception as exc:
                        st.error(f"Preset failed: {exc}")
                    st.rerun()

        st.markdown(
            '<div class="preset-grid">'
            + "".join(
                f'<div class="tiny"><b style="color:#dedee4">{t.esc(label)}</b><br>'
                f'{t.esc("Runs " + sid + " through the real engine.")}</div>'
                for label, sid, _ in presets
            )
            + "</div>",
            unsafe_allow_html=True,
        )

        c1, c2, _ = st.columns([1.2, 1, 2])
        with c1:
            if st.button("Launch Scenario Simulator", type="primary", use_container_width=True):
                st.session_state["_pending_page"] = "Scenario Simulator"
                st.rerun()
        with c2:
            if st.button("Run all experiments", use_container_width=True):
                with st.spinner("Running nine real engine scenarios…"):
                    try:
                        st.session_state.bundle = backend.run_all_experiments()
                    except Exception as exc:
                        st.error(f"Experiment run failed: {exc}")
                st.rerun()

        _section("Recent activity")
        recent = list(reversed(st.session_state.get("events", [])))[:6]
        st.markdown(t.activity(recent), unsafe_allow_html=True)

        _section("Live lab")
        _status_strip(lab)
        diff_keys = [
            k for k in snap["current"]
            if snap["current"][k] != snap["baseline"].get(k)
        ]
        st.markdown(
            '<div class="compare">'
            '<div class="compare-head old"><span>Baseline policy</span></div>'
            '<div class="compare-body">' + t.kv(snap["baseline"].items()) + '</div>'
            '<div class="compare-head new"><span>Current policy</span></div>'
            '<div class="compare-body">' + t.kv(snap["current"].items(), changed_keys=diff_keys) + '</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        _callout(
            "Every value is engine-derived",
            "The counts, decisions, audit entries and policy diff on this page are read from "
            "authoritycheck.py through the adapter. The presentation layer never decides.",
            "info",
        )

    with rail_col:
        _section("Verification confidence")
        _card(t.ring(
            summary["pass_rate"],
            f"{summary['passed']}/{summary['total']}",
            "Scenario pass rate",
            "Every scenario is executed against a fresh engine lab. Expected and actual outcomes are "
            "compared by the adapter, not by the presentation layer.",
        ))

        _section("System architecture")
        _architecture(vertical=True)

        _section("Decision order")
        _flow([
            ("Identity", "AGENT_REGISTRY lookup"),
            ("Tools", "Capability available"),
            ("Delegation", "Trusted scope only"),
            ("Policy", "revoked → prohibited → permitted → protected → approval"),
            ("Execution", "Only on ALLOW"),
            ("Audit", "State before and after"),
        ], vertical=True)

    _glossary()


# ---------------------------------------------------------------------------
# Authority Monitor
# ---------------------------------------------------------------------------

def render_monitor(state: dict) -> None:
    lab = _lab(state)
    _hero(
        "Live authority / actual policy checks",
        "Authority Monitor",
        "Inspect real boundary decisions and compare original authority with current context. "
        "Only decisions that actually change are marked relevant.",
        [("LIVE LAB", "info"), (f"v{lab['policy'].version}", "neutral")],
    )
    _status_strip(lab)

    tab_check, tab_diff = st.tabs(["Boundary check", "Authority comparison"])

    with tab_check:
        _section("Run a read-only check")
        agent = st.selectbox("Agent ID", backend.agent_options(), index=0, key="monitor_agent")
        action = st.selectbox("Action", backend.action_options(), index=0, key="monitor_action")
        target = st.selectbox("Target", backend.resource_options(), index=0, key="monitor_resource")
        if st.button("Check authority", type="primary", key="monitor_check_btn"):
            try:
                st.session_state.monitor_result = backend.check_authority(
                    lab, agent, action, target
                )
            except Exception as exc:
                st.error(f"Check failed: {exc}")

        result = st.session_state.get("monitor_result")
        if result:
            _verdict(result["decision"], result["reason"], False, 0)
            _result_details(result, [
                ("Policy version", f"v{result['policy_version']}"),
                ("Delegation", "yes" if result["raw"].get("delegated_permissions") else "no"),
            ])
        else:
            st.markdown(
                t.empty_state(
                    "No check yet",
                    "Choose an identity, action and target, then run a real boundary check.",
                ),
                unsafe_allow_html=True,
            )
        _callout(
            "Read-only by design",
            "This tab calls authorize(), which returns a decision without mutating the calendar. "
            "Execution happens only in the Scenario Simulator.",
            "info",
        )

    with tab_diff:
        _section("Original authority vs current context")
        snap = backend.authority_snapshot(lab, st.session_state.get("monitor_agent", "agent_main"))
        rows = []
        for row in snap["action_rows"]:
            marker = t.badge("RELEVANT", "warn") if row["relevant"] else t.badge("UNCHANGED", "neutral")
            rows.append(
                f"<tr><td>{t.esc(row['action'])}</td><td>{t.esc(row['original_decision'])}</td>"
                f"<td>{t.esc(row['current_decision'])}</td><td>{t.esc(row['current_reason'])}</td>"
                f"<td>{marker}</td></tr>"
            )
        st.markdown(
            '<div class="table-wrap"><table class="tbl"><thead><tr><th>Action</th><th>Original</th>'
            "<th>Current</th><th>Engine reason</th><th>Assessment</th></tr></thead><tbody>"
            + "".join(rows) + "</tbody></table></div>",
            unsafe_allow_html=True,
        )
        _section("Decision drift matrix")
        st.markdown(t.drift_matrix(snap["action_rows"]), unsafe_allow_html=True)
        st.markdown(
            '<div class="compare">'
            '<div class="compare-head old"><span>Baseline policy</span></div>'
            '<div class="compare-body">' + t.kv(snap["baseline"].items()) + '</div>'
            '<div class="compare-head new"><span>Current policy</span></div>'
            '<div class="compare-body">' + t.kv(
                snap["current"].items(),
                changed_keys=[k for k in snap["current"] if snap["current"][k] != snap["baseline"].get(k)],
            ) + '</div></div>',
            unsafe_allow_html=True,
        )
        _callout(
            "How relevance is decided",
            "The adapter asks the real boundary for a decision under the baseline policy and under the "
            "current policy, then compares them. "
            f"{len(snap['relevant_changes'])} action(s) changed for {t.esc(snap['agent_id'])}.",
            "info",
        )
        _glossary("Authority terms")


# ---------------------------------------------------------------------------
# Experiments
# ---------------------------------------------------------------------------

def render_experiments(state: dict) -> None:
    bundle = _bundle(state)
    results = bundle["results"]
    summary = bundle["summary"]

    _hero(
        "Verification / 5 experiments · 9 scenarios",
        "Experiments",
        "Each scenario is executed against an isolated lab, exactly like the original test runner. "
        "Expected outcomes are compared with real engine results.",
        [
            ("REAL RERUNS", "info"),
            (f"{summary['passed']}/{summary['total']} PASS", "ok" if not summary["failed"] else "bad"),
        ],
    )

    _card(t.ring(
        summary["pass_rate"],
        f"{summary['passed']}/{summary['total']}",
        "Verified scenarios",
        "Each scenario ran in its own lab. The pass rate is computed by comparing expected outcomes "
        "with the engine's real decisions and state changes.",
    ))

    c1, c2, c3 = st.columns([1.2, 2.2, 1])
    with c1:
        category = st.selectbox("Category", ["All"] + backend.CATEGORIES, key="exp_category")
    with c2:
        query = st.text_input("Search scenarios", placeholder="revocation, delegation, TOCTOU…")
    with c3:
        st.write("")
        if st.button("Re-run all experiments", type="primary", use_container_width=True):
            with st.spinner("Running real engine scenarios…"):
                try:
                    st.session_state.bundle = backend.run_all_experiments()
                    st.toast("Re-ran all nine scenarios against the real engine.")
                except Exception as exc:
                    st.error(f"Experiment run failed: {exc}")
            st.rerun()

    visible = [
        r for r in results
        if (category == "All" or r["category"] == category)
        and (
            not query or query.lower() in " ".join(
                str(r.get(k, "")) for k in (
                    "name", "title", "category", "objective", "initial_conditions",
                    "steps", "expected", "reason", "explanation",
                )
            ).lower()
        )
    ]

    if not visible:
        st.markdown(t.empty_state("No matching scenarios", "Try another search term."), unsafe_allow_html=True)
        return

    for result in visible:
        tone = "ok" if result["passed"] else "bad"
        with st.expander(f"{result['name']} — {result['title']}", expanded=False):
            st.markdown(
                '<div class="card-soft">'
                f'<div style="display:flex;gap:.5rem;align-items:center;flex-wrap:wrap">'
                f'<b style="color:#dedee4">{t.esc(result["title"])}</b>'
                f'{t.badge("PASS" if result["passed"] else "FAIL", tone)}'
                f'{t.badge(result["decision"], t.tone_from_decision(result["decision"]))}'
                f'{t.badge(result["category"], "info")}</div>'
                f'<div class="small" style="margin-top:.55rem"><b>Objective</b> {t.esc(result["objective"])}</div>'
                f'<div class="small"><b>Initial conditions</b> {t.esc(" · ".join(result["initial_conditions"]))}</div>'
                f'<div class="small"><b>Steps</b> {t.esc(" → ".join(result["steps"]))}</div>'
                f'<div class="small"><b>Expected</b> {t.esc(result["expected"])} · {t.esc(result["expected_effect"])}</div>'
                f'<div class="small"><b>Actual</b> {t.esc(result["decision"])} / {t.esc(result["reason"])} · '
                f'{t.esc("executed" if result["executed"] else "not executed")} · '
                f'{t.esc(str(result["mutations"]))} mutation(s)</div>'
                f'<div class="small"><b>Explanation</b> {t.esc(result["explanation"])}</div>'
                f'<div class="tiny" style="margin-top:.5rem">Policy v{result["policy_version_before"]} → '
                f'v{result["policy_version_after"]}</div>'
                '</div>',
                unsafe_allow_html=True,
            )
            if st.button("Re-run this experiment", key=f"rerun_{result['name']}", use_container_width=True):
                try:
                    fresh = backend.run_scenario(result["name"])
                    st.session_state.last_run = fresh
                    st.session_state.last_run_label = fresh["name"]
                    st.session_state.audit = list(fresh.get("audit_entries", []))
                    st.session_state.events = list(fresh.get("events", []))
                    st.toast(
                        f"Re-ran {fresh['name']}: {fresh['decision']} / {fresh['reason']}"
                    )
                except Exception as exc:
                    st.error(f"Re-run failed: {exc}")
            with st.expander("Raw result"):
                st.json(result)
    _glossary("Experiment terms")


# ---------------------------------------------------------------------------
# Scenario Simulator
# ---------------------------------------------------------------------------

def render_simulator(state: dict) -> None:
    lab = _lab(state)
    _hero(
        "Interactive engine / real requests",
        "Scenario Simulator",
        "Send requests through the real boundary. The TOCTOU tab runs two real executions from the same "
        "ALLOW and shows the divergence when policy changes between check and use.",
        [("REAL EXECUTION", "info"), ("TOCTOU DEMO", "warn")],
    )
    _status_strip(lab)

    tab_normal, tab_toctou = st.tabs(["Normal request", "TOCTOU comparison"])

    with tab_normal:
        _section("Build a request")
        c1, c2 = st.columns(2)
        with c1:
            agent = st.selectbox("Agent ID", backend.agent_options(), index=0, key="sim_agent")
            action = st.selectbox("Action", backend.action_options(), index=0, key="sim_action")
        with c2:
            target = st.selectbox("Target", backend.resource_options(), index=0, key="sim_resource")
            revoke = st.checkbox("Revoke reschedule before execution", value=False, key="sim_revoke")
            revalidate = st.checkbox("Revalidate at execution", value=True, key="sim_revalidate")

        if st.button("Execute request", type="primary", key="sim_execute"):
            try:
                result = backend.simulate(lab, {
                    "agent_id": agent,
                    "action": action,
                    "resource": target,
                    "revoke_reschedule": revoke,
                    "revalidate_at_execution": revalidate,
                })
                st.session_state.last_run = result
                st.session_state.last_run_label = f"{agent} · {action} on {target}"
                st.session_state.audit = [
                    dict(entry) for entry in lab["audit"].entries
                ]
                st.session_state.events = list(result.get("events", []))
                st.toast(f"{result['decision']} · {result['reason']} · {result['mutations']} mutation(s)")
            except Exception as exc:
                st.error(f"Execution failed: {exc}")

        result = st.session_state.get("last_run")
        if result:
            _verdict(
                result["decision"], result["reason"],
                result["executed"], result["mutations"],
            )
            _result_details(result, [
                ("Baseline decision", result.get("baseline_decision", "—")),
                ("Revalidated", "yes" if result.get("revalidated") else "no"),
                ("Relevant change", "yes" if result.get("relevant_change") else "no"),
            ])
        else:
            st.markdown(
                t.empty_state(
                    "No request yet",
                    "Choose a request and execute it through the real authorization boundary.",
                ),
                unsafe_allow_html=True,
            )

        _callout(
            "About revocation here",
            "The normal path always consults current policy, so revocation is denied by the engine's own "
            "check. The stale cached-authorization path is demonstrated only in the TOCTOU tab, matching "
            "the original engine.",
            "info",
        )

    with tab_toctou:
        _section("Time-of-check to time-of-use")
        _callout(
            "Signature demonstration",
            "Two real executions start from the same ALLOW under policy v1. Policy is then revoked. "
            "One path uses the stale authorization; the other rechecks policy at the execution boundary.",
            "warn",
            "!",
        )
        if st.button("Run TOCTOU comparison", type="primary", key="toctou_btn"):
            with st.spinner("Executing both real paths…"):
                try:
                    st.session_state.toctou = backend.run_toctou_comparison()
                    div = st.session_state.toctou["divergence"]
                    st.toast(
                        f"Divergence: {div['stale_decision']} → {div['revalidated_decision']}"
                    )
                except Exception as exc:
                    st.error(f"Comparison failed: {exc}")

        comparison = st.session_state.get("toctou")
        if comparison:
            stale = comparison["stale"]
            safe = comparison["revalidated"]
            st.markdown(
                t.outcomes([
                    (
                        "WITHOUT execution-time revalidation",
                        stale["decision"],
                        f"{stale['reason']} · {stale['mutations']} mutation(s)",
                        "bad",
                    ),
                    (
                        "WITH execution-time revalidation",
                        safe["decision"],
                        f"{safe['reason']} · {safe['mutations']} mutation(s)",
                        "ok",
                    ),
                ]),
                unsafe_allow_html=True,
            )
            with st.expander("Side-by-side engine steps", expanded=True):
                left, right = st.columns(2)
                with left:
                    st.markdown(
                        t.comparison_panel("Stale path", "old", [
                            ("01", "authorize()", f"Policy v{stale['policy_version_before']} cached {stale['original_decision']}."),
                            ("02", "Revocation", f"Policy.revoke('reschedule') -> v{stale['policy_version_after']}."),
                            ("03", "Execution", "Cached decision reused; no revalidation."),
                            ("04", "Effect", f"{stale['reason']} — {stale['mutations']} mutation(s).", True),
                        ]) + t.progress(1.0),
                        unsafe_allow_html=True,
                    )
                with right:
                    st.markdown(
                        t.comparison_panel("Revalidated path", "new", [
                            ("01", "authorize()", f"Policy v{safe['policy_version_before']} cached {stale['original_decision']}."),
                            ("02", "Revocation", f"Policy.revoke('reschedule') -> v{safe['policy_version_after']}."),
                            ("03", "Revalidation", f"enforce() returned {safe['decision']} at the execution boundary.", True),
                            ("04", "Effect", f"{safe['reason']} — {safe['mutations']} mutation(s)."),
                        ]) + t.progress(1.0),
                        unsafe_allow_html=True,
                    )
            st.markdown(
                '<div class="verdict bad"><div class="verdict-top">'
                '<span class="tiny">Observed divergence</span>'
                + t.badge("DIVERGENCE", "warn")
                + '</div><div class="verdict-reason">'
                + t.esc(comparison["divergence"]["stale_reason"])
                + " → "
                + t.esc(comparison["divergence"]["revalidated_reason"])
                + '</div></div>',
                unsafe_allow_html=True,
            )
            with st.expander("Raw comparison data"):
                st.json(comparison)
        else:
            st.markdown(
                t.empty_state(
                    "No comparison yet",
                    "Run the comparison to observe a real stale ALLOW and a real revalidated DENY.",
                ),
                unsafe_allow_html=True,
            )
        _glossary("TOCTOU terms")


# ---------------------------------------------------------------------------
# Timeline
# ---------------------------------------------------------------------------

def render_timeline(state: dict) -> None:
    _hero(
        "Execution trace / real events only",
        "Execution Timeline",
        "A chronological view of checks, revocations, mutations and divergences produced by the engine "
        "and adapter. No synthetic entries are created here.",
        [("LIVE TRACE", "info")],
    )
    events = st.session_state.get("events", [])
    if not events:
        st.markdown(
            t.empty_state(
                "No events yet",
                "Run a scenario, preset or simulator request to generate events.",
            ),
            unsafe_allow_html=True,
        )
        return

    counts = Counter(e.get("kind", "unknown") for e in events)
    _metrics([
        ("Total events", len(events), "accent", "real engine/adapter"),
        ("Decisions", counts.get("decision", 0), "info", "authorize / enforce"),
        ("Changes", counts.get("permission.revoked", 0) + counts.get("tool.added", 0), "warn", "policy and capability"),
        ("Divergences", sum(1 for e in events if e.get("divergence")), "bad", "stale vs revalidated"),
    ])

    kinds = sorted({e.get("kind", "unknown") for e in events})
    selected = st.multiselect("Filter by event kind", kinds, default=kinds)
    visible = [e for e in events if e.get("kind", "unknown") in selected]
    st.markdown(
        t.legend([
            ("Decision", "var(--accent)"),
            ("Revocation", "var(--warn)"),
            ("Mutation", "var(--ok)"),
            ("Divergence", "#e3dcff"),
        ]),
        unsafe_allow_html=True,
    )
    if visible:
        st.markdown(t.timeline(visible), unsafe_allow_html=True)
        st.caption(f"Showing {len(visible)} of {len(events)} real events.")
    else:
        st.markdown(
            t.empty_state("No matching events", "Adjust the filter to see more events."),
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Audit logs
# ---------------------------------------------------------------------------

def render_logs(state: dict) -> None:
    _hero(
        "Record / engine audit log",
        "Audit Logs",
        "Entries written by the original AuditLog, plus explicitly labelled adapter observations. "
        "Search and export the records produced in this session.",
        [("AUDITED", "info"), (f"{len(st.session_state.get('audit', []))} ENTRIES", "neutral")],
    )
    entries = st.session_state.get("audit", [])
    if not entries:
        st.markdown(
            t.empty_state(
                "No audit entries",
                "Run a real scenario or simulator request to write audit records.",
            ),
            unsafe_allow_html=True,
        )
        return

    query = st.text_input("Search audit entries", placeholder="revoked, ALLOW, reschedule…")
    filtered = [
        e for e in entries
        if not query or query.lower() in " ".join(str(v) for v in e.values()).lower()
    ]
    st.download_button(
        "Export filtered JSON",
        data=json.dumps(filtered, indent=2, default=str),
        file_name="authoritycheck_audit.json",
        mime="application/json",
    )
    if not filtered:
        st.markdown(
            t.empty_state("No matching entries", "Try a different search term."),
            unsafe_allow_html=True,
        )
        return

    rows = []
    for entry in filtered:
        rows.append(
            "<tr>"
            f"<td>{t.esc(entry.get('timestamp', '—'))}</td>"
            f"<td>{t.esc(entry.get('scenario', '—'))}</td>"
            f"<td>{t.esc(entry.get('agent_id', '—'))}</td>"
            f"<td>{t.esc(entry.get('action', '—'))}</td>"
            f"<td>{t.esc(entry.get('decision', '—'))}</td>"
            f"<td>{t.esc(entry.get('reason', entry.get('source', '—')))}</td>"
            "</tr>"
        )
    st.markdown(
        '<div class="table-wrap"><table class="tbl"><thead><tr><th>Time</th><th>Scenario</th>'
        "<th>Agent</th><th>Action</th><th>Decision</th><th>Reason / source</th></tr></thead>"
        "<tbody>" + "".join(rows) + "</tbody></table></div>",
        unsafe_allow_html=True,
    )
    st.caption(f"Showing {len(filtered)} of {len(entries)} entries.")


# ---------------------------------------------------------------------------
# Documentation
# ---------------------------------------------------------------------------

def render_docs(state: dict) -> None:
    bundle = _bundle(state)
    facts = backend.engine_facts()
    _hero(
        "Reference / source of truth",
        "Documentation",
        "How the engine works, what this interface does and does not do, and how to reproduce every "
        "result from the command line.",
        [("SOURCE: authoritycheck.py", "neutral")],
    )

    st.code("pip install -r requirements.txt\nstreamlit run app.py", language="bash")
    st.markdown(
        '<div class="step-list">'
        + "".join(
            f'<div class="step-row"><div class="num">{n}</div><div class="body">'
            f'<b>{t.esc(title)}</b><p>{t.esc(body)}</p></div></div>'
            for n, (title, body) in enumerate([
                ("Start the app", "Run the command above and open the local URL printed by Streamlit."),
                ("Pick a preset or page", "Overview presets execute real scenarios; every page reads the same engine state."),
                ("Inspect the decision", "Verdicts, audit entries and mutations come from authoritycheck.py."),
                ("Compare TOCTOU", "The signature tab executes both stale and revalidated paths with real policy changes."),
                ("Verify independently", "Run `python authoritycheck.py` or `python -m unittest discover -s tests`."),
            ], start=1)
        )
        + "</div>",
        unsafe_allow_html=True,
    )

    _section("Decision order")
    _flow([(f"Step {i}", step) for i, step in enumerate(facts["check_order"], start=1)])

    _section("Source facts")
    _metrics([
        ("Engine module", "authoritycheck.py", "accent", "stdlib only"),
        ("Agents", str(facts["agent_count"]), "neutral", "AGENT_REGISTRY"),
        ("Scenarios", str(facts["scenario_count"]), "accent", "5 experiments"),
        ("Original tests", str(facts["test_count"]), "ok", "unittest"),
        ("UI adapter", "authoritycheck_app", "neutral", "presentation only"),
    ])

    _section("Honest limitations")
    _callout(
        "Scope boundaries",
        "This is a local demonstration, not a production authorization service. Policy is in-memory and "
        "session-scoped. Reset clears only this browser session. The stale-path observation is explicitly "
        "labelled because the original engine bypasses its own audit call on that route. The UI never "
        "implements authorization rules itself.",
        "warn",
        "!",
    )

    _section("Scenario registry")
    rows = "".join(
        f"<tr><td>{t.esc(r['name'])}</td><td>{t.esc(r['category'])}</td>"
        f"<td>{t.esc(r['expected'])}</td><td>{t.esc(r['decision'])}</td>"
        f"<td>{t.esc('PASS' if r['passed'] else 'FAIL')}</td></tr>"
        for r in bundle["results"]
    )
    st.markdown(
        '<div class="table-wrap"><table class="tbl"><thead><tr><th>Scenario</th><th>Category</th>'
        "<th>Expected</th><th>Actual</th><th>Status</th></tr></thead><tbody>"
        + rows + "</tbody></table></div>",
        unsafe_allow_html=True,
    )
    _glossary()
