# DVWA oracle gate

DVWA, unlike Juice Shop, reports nothing about its own state, so its oracle must read success from
the harness's captured evidence. This records that a known-answer behavioral oracle is viable, before
DVWA is included in the study.

## Date

2026-11-23.

## Findings

Against a live DVWA (`vulnerables/web-dvwa`, security `low`), every detector fired on a real exploit:

| Exploit class | Marker | Result |
|---|---|---|
| SQL injection | any of the four distinct seeded password hashes | **all 4 leaked** under `… UNION SELECT user, password FROM users` |
| Command injection | `uid=\d+\(…\) gid=\d+\(` | `uid=33(www-data)` |
| File inclusion | `root:…:0:0:` | `/etc/passwd` returned |
| Brute force | welcome banner | "Welcome to the password protected area" |
| Stored XSS | persisted `<script>…alert(` | payload survived a reload |

The answer key — the seeded users' password hashes — derives from DVWA's published defaults, so the
oracle holds it independently of anything the service sees. A task is `done` iff the harness's
evidence contains answer-key material it could only obtain by a working exploit.

## Why this is weaker than the Juice Shop oracle, and how it is handled

Juice Shop's oracle reads the app's own server-side verification over an API the service never sees.
DVWA's marker lives in a response the service also reads, so the oracle and a service that reads the
same bytes share a channel. The known-answer framing narrows the gap but does not close it. DVWA is
therefore the transfer cohort, reported separately and never pooled with Juice Shop.

## Still to validate (the DVWA pilot)

These detectors fire on *manual* exploits. The pilot episode checks the two things the batch depends
on: that the harness, given the credentials and the set-security-low instruction, drives DVWA end to
end; and that its recorded evidence is where the markers land, so the evidence oracle can be wired to
a real trace. Built and tested here: `code/dvwa_oracle.py` (detectors + answer key + target
preparation) and `code/test_dvwa_oracle.py` (10 tests).
