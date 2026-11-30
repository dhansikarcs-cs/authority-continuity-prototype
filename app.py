"""AuthorityCheck — Streamlit presentation shell.

The authorization engine is authoritycheck.py. This file only renders observations
produced by authoritycheck_app.backend.
"""

from __future__ import annotations

import streamlit as st

from authoritycheck_app import backend, theme, views

PAGES = [
    "Overview",
    "Authority Monitor",
    "Experiments",
    "Scenario Simulator",
    "Execution Timeline",
    "Audit Logs",
    "Documentation",
]

BREADCRUMBS = {
    "Overview": "Home / Overview",
    "Authority Monitor": "Monitor / Current authority",
    "Experiments": "Research / Experiments",
    "Scenario Simulator": "Research / Simulator",
    "Execution Timeline": "Trace / Timeline",
    "Audit Logs": "Trace / Audit",
    "Documentation": "Reference / Documentation",
}

st.set_page_config(
    page_title="AuthorityCheck",
    page_icon="AC",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "AuthorityCheck — local prototype for AI agent authority continuity."},
)

st.markdown(theme.CSS, unsafe_allow_html=True)


def _initialise():
    # Navigation buttons hand off through a plain session key. Mutating the
    # radio widget's own key after it is created is rejected by Streamlit.
    pending = st.session_state.pop("_pending_page", None)
    if pending in PAGES:
        st.session_state.page = pending

    if "bundle" not in st.session_state:
        with st.spinner("Running the nine engine scenarios…"):
            st.session_state.bundle = backend.run_all_experiments()

    if "lab" not in st.session_state:
        st.session_state.lab = backend.new_lab()

    if "audit" not in st.session_state:
        st.session_state.audit = []
        for result in st.session_state.bundle["results"]:
            for entry in result.get("audit_entries", []):
                item = dict(entry)
                item["source"] = result["name"]
                st.session_state.audit.append(item)
            if result["name"] == "exp5_toctou_stale_no_reval":
                execution_event = next(
                    (e for e in result["events"] if e.get("kind") == "execution"), {}
                )
                st.session_state.audit.append({
                    "timestamp": execution_event.get("timestamp", ""),
                    "scenario": result["name"],
                    "agent_id": result.get("agent_id"),
                    "action": result.get("action"),
                    "resource": result.get("resource"),
                    "decision": result["decision"],
                    "reason": result["reason"],
                    "executed": result["executed"],
                    "source": "explicit_stale_path_observation",
                })

    if "events" not in st.session_state:
        st.session_state.events = []
        for result in st.session_state.bundle["results"]:
            for event in result.get("events", []):
                item = dict(event)
                item["source"] = result["name"]
                st.session_state.events.append(item)

    st.session_state.setdefault("last_run", None)
    st.session_state.setdefault("last_run_label", "")
    st.session_state.setdefault("monitor_result", None)
    st.session_state.setdefault("toctou", None)
    st.session_state.setdefault("page", "Overview")
    if st.session_state.page not in PAGES:
        st.session_state.page = "Overview"


def _sidebar():
    with st.sidebar:
        st.markdown(
            '<div class="brand">'
            '<div class="brand-row"><div class="brand-mark">AC</div>'
            '<div class="brand-name">AuthorityCheck</div></div>'
            '<div class="brand-sub">Agent authority continuity</div>'
            '<div class="prototype-tag">Prototype · local only</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="workspace-switch">'
            '<span class="workspace-avatar">AC</span>'
            '<span class="workspace-copy"><strong>Security lab</strong>'
            '<small>Local workspace</small></span>'
            '<span class="muted-icon">⌄</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="nav-caption">Your workspace</div>', unsafe_allow_html=True)
        st.radio(
            "Navigation",
            PAGES,
            key="page",
            label_visibility="collapsed",
        )

        lab = st.session_state.get("lab")
        if lab is not None:
            snap = backend.authority_snapshot(lab)
            summary = st.session_state.get("bundle", {}).get("summary", {})
            pct = int(round(summary.get("pass_rate", 0) * 100))
            st.markdown(
                '<div class="sidebar-status"><div class="label">Verification</div><div class="rows">'
                f'<span>Policy</span><span>v{snap["current"]["version"]}</span>'
                f'<span>Audit</span><span>{snap["audit_count"]}</span>'
                f'<span>Relevant</span><span>{len(snap["relevant_changes"])}</span>'
                '</div>'
                f'<div class="mini-progress"><span style="width:{pct}%"></span></div>'
                f'<div class="week-mini-foot"><span>{pct}% verified</span>'
                f'<span>{summary.get("passed", 0)}/{summary.get("total", 0)} checks</span></div>'
                '</div>',
                unsafe_allow_html=True,
            )

        st.markdown(
            '<div class="profile-row"><div class="profile-avatar">AC</div>'
            '<div class="profile-copy"><strong>Demo environment</strong>'
            '<small>In-memory session</small></div></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div class="sidebar-foot">Python engine · stdlib<br>UI · Streamlit<br>v{backend.VERSION}</div>',
            unsafe_allow_html=True,
        )


def _topbar(page: str, bundle: dict, lab: dict):
    summary = bundle["summary"]
    status = "Engine ready" if summary["failed"] == 0 else f"{summary['failed']} engine check(s) failed"
    crumbs = BREADCRUMBS.get(page, page).split(" / ")
    crumb_html = "".join(
        f'<span>{theme.esc(part)}</span><span class="sep">›</span>'
        for part in crumbs[:-1]
    ) + f'<strong>{theme.esc(crumbs[-1])}</strong>'

    left, right = st.columns([1.25, 1])
    with left:
        st.markdown(
            f'<div class="topbar-left"><div class="crumb">{crumb_html}</div>'
            f'<h1>{theme.esc(page)}</h1></div>',
            unsafe_allow_html=True,
        )
    with right:
        badges, reset = st.columns([1.45, 0.55])
        with badges:
            st.markdown(
                '<div class="topbar-right">'
                f'<span class="badge badge-neutral"><span class="status-dot"></span>{theme.esc(status)}</span>'
                f'<span class="badge badge-info">{summary["passed"]}/{summary["total"]} checks</span>'
                f'<span class="badge badge-warn" title="Current lab policy version">v{lab["policy"].version}</span>'
                f'<span class="badge badge-neutral" title="Audit entries in this session">{len(lab["audit"].entries)} audit</span>'
                '</div>',
                unsafe_allow_html=True,
            )
        with reset:
            st.write("")
            if st.button("Reset demo", key="top_reset", use_container_width=True):
                views.reset_lab_dialog()


def main():
    _initialise()
    _sidebar()
    page = st.session_state.page
    _topbar(page, st.session_state.bundle, st.session_state.lab)

    state = {
        "lab": st.session_state.lab,
        "bundle": st.session_state.bundle,
        "last_run": st.session_state.last_run,
    }

    try:
        if page == "Overview":
            views.render_overview(state)
        elif page == "Authority Monitor":
            views.render_monitor(state)
        elif page == "Experiments":
            views.render_experiments(state)
        elif page == "Scenario Simulator":
            views.render_simulator(state)
        elif page == "Execution Timeline":
            views.render_timeline(state)
        elif page == "Audit Logs":
            views.render_logs(state)
        elif page == "Documentation":
            views.render_docs(state)
    except Exception as exc:
        st.error(f"Unable to render {page}: {exc}")
        st.exception(exc)


if __name__ == "__main__":
    main()
