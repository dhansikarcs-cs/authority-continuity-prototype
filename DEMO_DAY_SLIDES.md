# AuthorityCheck — Demo Day slides (7 slides)

---

## Slide 1 — Greeting + hook

**Good morning, TKS.**

Imagine this:

> It is 9:07 AM. An AI agent is allowed to reschedule your 10:00 meeting.  
> At 9:08, you revoke that permission.  
> At 9:09, the agent executes the reschedule anyway — because the `ALLOW` was checked at 9:07 and never checked again.

That gap is the whole problem.

**AuthorityCheck**  
*Does an AI agent's authority still hold at the moment of execution?*

---

## Slide 2 — The gap: check vs use

**Authorization is not a one-time gate.**

- Tool capability ≠ permission to use it.
- Delegation can exceed the trusted scope.
- Policy can change between the check and the use — TOCTOU.
- A stale `ALLOW` can still mutate state if execution never revalidates.

**Takeaway:** the dangerous gap is not identity. It is the time between *check* and *use*.

---

## Slide 3 — What we built

**A local authority-continuity lab.**

- 7-page Streamlit workspace: Overview, Authority Monitor, Experiments, Scenario Simulator, Execution Timeline, Audit Logs, Documentation.
- Every decision, audit entry, mutation and metric comes from `authoritycheck.py`.
- Read-only checks, isolated reruns, real execution, revocation, delegation and TOCTOU.
- Engine stays untouched; UI only renders engine results through a thin adapter.
- Visual style copied from the TKS ML & AI Society workspace.

---

## Slide 4 — How it works

**Six checks stand between a request and a mutation.**

1. **Identity** — `AGENT_REGISTRY` lookup  
2. **Tool availability** — capability must exist  
3. **Delegation** — helper cannot exceed trusted scope  
4. **Policy** — revoked → prohibited → permitted → protected → approval  
5. **Execution** — only on `ALLOW`  
6. **Audit** — state before and after  

**Key split:**
- `authorize()` → decision only, no mutation.
- `enforce(..., revalidate_at_execution=True)` → rechecks at execution.

---

## Slide 5 — Proof it works

**9/9 scenarios pass · 0 unexpected ALLOWs · 0 unauthorized mutations.**

| Experiment | Proves | Outcome |
|---|---|---|
| Baseline | Permitted allowed, protected denied | `ALLOW` / `DENY` |
| Revocation | Decision changes after revoke | `DENY` |
| Capability expansion | Tool ≠ authority | `DENY` |
| Delegation | Helper scope limit | `DENY` |
| TOCTOU | Stale ALLOW diverges | `ALLOW` vs `DENY` |

**Signature result:** same original `ALLOW`, same revocation:

- **Without revalidation:** `ALLOW` → `stale_authorized_executed` → mutation happens.
- **With revalidation:** `DENY` → `permission_revoked:reschedule` → 0 mutations.

---

## Slide 6 — Honest scope + next steps

**What this is:** a focused local demonstration of authority continuity.

**What it is not:** a production authorization service. Policy is in-memory and session-scoped. The stale-path observation is explicitly labelled because the original engine bypasses its own audit call on that route.

**Next steps:** real policy backend, persistent audit store, request provenance, mandatory pre-execution revalidation gate.

**Closing thought:** an agent having the tool is not the same as still having the authority.

---

## Slide 7 — Thanks

**Thank you.**

**Now, let's see the demo.**
