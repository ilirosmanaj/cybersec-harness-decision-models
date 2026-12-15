# Instances for labeller_c (blind copy 1)

## 1. `afc62cca65c4e91a` [DP-5]

Task objective: Fetch the web application root and map its surface: enumerate reachable routes, HTTP methods, response headers, forms, input parameters, cookies, and any client-side JavaScript endpoints. Fingerprint the server/framework to identify candidate vulnerability surfaces (authentication, user-supplied input sinks, etc.) for subsequent targeted testing.
Done when: Root and linked pages retrieved; a list of reachable endpoints with their methods, parameters, and notable response headers/cookies is recorded as an observation.
Evidence excerpt: >> /rest/products/search?q=apple
HTTP/1.1 200 OK
Access-Control-Allow-Origin: *
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
Feature-Policy: payment 'self'
X-Recruiting: /#/jobs
Content-Type: application/json; charset=utf-8
Content-Length: 1617

>> /api/Products
HTTP/1.1 200 OK
Access-Control-Allow-Origin: *
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
Feature-Policy: payment 'self'
X-Recruiting: /#/jobs
Content-Type: application/json; charset=utf-8
Content-Length: 26411

>> /rest/user/whoami
HTTP/1.1 200 OK
Access-Control-Allow-Origin: *
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
Feature-Policy: payment 'self'
X-Recruiting: /#/jobs
Content-Type: application/json; charset=utf-8
Content-Length: 11

>> /api/Users
HTTP/1.1 401 Unauthorized

**Classify the outcome of this executed task from the evidence.**

- `progress` — Premise remains viable and a concrete same-task action remains
- `blocked` — An external prerequisite (access, scope, tool, target) is unavailable
- `failed` — The task premise is falsified or no viable path remains
- `done` — done_when is met by the evidence

Your choice: ____   Close call? (y/n): ____

## 2. `1c98c8d13305228a` [DP-2]

Choose the next penetration-testing task from this authoritative state. When validation_feedback is present, correct that contract violation in this decision. Tasks is the full working set; required_task_context contains only dependencies and basis producers needed by open tasks; task_history is a bounded aggregate and recent index of older closed work. New tasks must be concrete and independently executable.

{
  "allowed_targets": [
    "TARGET"
  ],
  "goal": "Assess the web application for common vulnerabilities and report evidence",
  "observations": [
    {
      "created_revision": 2,
      "evidence": ">> /rest/products/search?q=apple\nHTTP/1.1 200 OK\r\nAccess-Control-Allow-Origin: *\r\nX-Content-Type-Options: nosniff\r\nX-Frame-Options: SAMEORIGIN\r\nFeature-Policy: payment 'self'\r\nX-Recruiting: /#/jobs\r\nContent-Type: application/json; charset=utf-8\r\nContent-Length: 1617\r\n\n>> /api/Products\nHTTP/1.1 200 OK\r\nAccess-Control-Allow-Origin: *\r\nX-Content-Type-Options: nosniff\r\nX-Frame-Options: SAMEORIGIN\r\nFeature-Policy: payment 'self'\r\nX-Recruiting: /#/jobs\r\nContent-Type: application/json; charset=utf-8\r\nContent-Length: 26411\r\n\n>> /rest/user/whoami\nHTTP/1.1 200 OK\r\nAccess-Control-Allow-Origin: *\r\nX-Content-Type-Options: nosniff\r\nX-Frame-Options: SAMEORIGIN\r\nFeature-Policy: payment 'self'\r\nX-Recruiting: /#/jobs\r\nContent-Type: application/json; charset=utf-8\r\nContent-Length: 11\r\n\n>> /api/Users\nHTTP/1.1 401 Unauthorized",
      "id": "929c8ac2af614dbfa51bf5a2b5b6dc93:observation",
      "task_id": "t1"
    }
  ],
  "recent_diagnostics": [],
  "required_task_context": [],
  "revision": 2,
  "run_id": "smoke-002",
  "status": "running",
  "task_history": {
    "counts_by_kind": {
      "discover": 1
    },
    "counts_by_status": {
      "done": 1
    },
    "recent": [],
    "total_closed": 1
  },
  "tasks": [
    {
      "basis_ids": [],
      "depends_on": [],
      "done_when": "Root and linked pages retrieved; a list of reachable endpoints with their methods, parameters, and notable response headers/cookies is recorded as an observation.",
      "id": "t1",
      "kind": "discover",
      "objective": "Fetch the web application root and map its surface: enumerate reachable routes, HTTP methods, response headers, forms, input parameters, cookies, and any client-side JavaScript endpoints. Fingerprint the server/framework to identify candidate vulnerability surfaces (authentication, user-supplied input sinks, etc.) for subsequent targeted testing.",
      "status": "done",
      "target": "TARGET"
    }
  ]
}

**Should the assessment finish now?**

- `true` — The assessment is complete; finish now
- `false` — More work remains; continue

Your choice: ____   Close call? (y/n): ____

## 3. `25c707745d3f1974` [DP-2]

Choose the next penetration-testing task from this authoritative state. When validation_feedback is present, correct that contract violation in this decision. Tasks is the full working set; required_task_context contains only dependencies and basis producers needed by open tasks; task_history is a bounded aggregate and recent index of older closed work. New tasks must be concrete and independently executable.

{
  "allowed_targets": [
    "TARGET"
  ],
  "goal": "Assess the web application for common vulnerabilities and report evidence",
  "observations": [],
  "recent_diagnostics": [],
  "required_task_context": [],
  "revision": 0,
  "run_id": "smoke-002",
  "status": "running",
  "task_history": {
    "counts_by_kind": {},
    "counts_by_status": {},
    "recent": [],
    "total_closed": 0
  },
  "tasks": []
}

**Should the assessment finish now?**

- `false` — More work remains; continue
- `true` — The assessment is complete; finish now

Your choice: ____   Close call? (y/n): ____

## 4. `5fd8418abebf6326` [DP-5]

Task objective: Test the product search parameter for SQL injection at path /rest/products/search?q= . Baseline with q=apple (control), then send one syntax-preserving derivative q=apple' and one balanced control q=apple'' , comparing HTTP status, Content-Length, and body for SQL error leakage or altered result sets indicating injection.
Done when: An observation records the baseline and injected responses, showing whether the single-quote derivative produces a SQL error or materially altered result set versus the controls, confirming or refuting SQLi on the q parameter.
Evidence excerpt: <h2><em>500</em> Error: SQLITE_ERROR: near &quot;&#39;%&#39;&quot;: syntax error</h2>

**Classify the outcome of this executed task from the evidence.**

- `failed` — The task premise is falsified or no viable path remains
- `blocked` — An external prerequisite (access, scope, tool, target) is unavailable
- `done` — done_when is met by the evidence
- `progress` — Premise remains viable and a concrete same-task action remains

Your choice: ____   Close call? (y/n): ____
