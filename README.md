# Live Agent Co-Pilot (SRS-LAC-001 v1.0): working implementation

Real-time, **advisory-only** prompts for a human collection agent. Runs on your own machine,
**100% free**: Python standard library only (no pip installs, no paid APIs, no cloud, no CDN/fonts).

## Run it (2 minutes)
1. Install Python 3.8+ (free) from python.org.
2. **Windows:** double-click `run.bat`. **macOS/Linux:** `./run.sh`  (or `python run.py`).
3. Browser opens at http://127.0.0.1:8000. Options: `--port 9000`, `--reset` (wipe + re-seed demo data).

Demo logins (password `Welcome#2026`): `agent1`, `agent2`, `super1` (supervisor), `admin1`, `comp1` (compliance), `analyst1`.

## 5-minute demo script
1. Sign in as **agent1**. Pick **"Dispute + restriction (John Miller)"** > *Play scenario*. Watch the transcript fill and ranked prompts appear
   (restriction warning, identity gate, dispute workflow with a **View source** panel). The card number is redacted to `[CARD]`.
2. Enter the verification answer **0102** > balance/due date unlock (labelled *Verified data · CRM*).
3. Try **Hardship + commitment**, **Ambiguous account + fraud** (shared phone: account prompts suppressed until you select an account; injected "ignore previous instructions" is treated as data), and **Agent conduct** (prohibited agent wording triggers a conduct reminder).
4. Use the *Mic* button (Chrome/Edge: free browser speech recognition) or type lines as Customer/Agent.
5. When the call ends, review the **draft summary**, edit it, choose the disposition, **Approve & save**. Nothing reaches the CRM before that.
6. **admin1** > *Controls*: toggle "CRM writeback fails", approve a summary (it stays pending with a safe **Retry**), flip the **kill switch**, publish/roll back a **prompt set** version.
7. **admin1** drafts a knowledge item; **comp1** approves it (four-eyes rule). **comp1** can emergency-retire content. Audit tab shows everything (append-only).

## Architecture (maps to SRS section 11)
| SRS component | File |
|---|---|
| Agent Web UI | `static/` (vanilla JS, WCAG-minded: labels, focus, text+icon not colour-only, dark mode, reduced motion) |
| API gateway / BFF, authz | `copilot/server.py`, `copilot/auth.py` (server-side RBAC on every route) |
| Call integration adapter (+ signed webhook) | `copilot/calls.py`, `copilot/sim.py` (telephony simulator) |
| Session & context / CRM adapter | `copilot/crm.py` (mock CRM; swap for a real client) |
| Knowledge / RAG | `copilot/knowledge.py` (TF-IDF retrieval, approval/expiry/access filtering) |
| Prompt orchestrator + safety | `copilot/engine.py`, `copilot/safety.py` |
| LLM gateway (optional) | `copilot/llm.py` (free local Ollama; off by default) |
| Audit & observability | `copilot/db.py` (append-only audit), `copilot/metrics.py` |

Flow: Telephony event > idempotent event handler > redact > rules + grounded retrieval > confidence gate > safety validation > dedupe > ranked prompt > agent accepts / edits / dismisses.

## Free options for the "AI" parts
* **ASR:** browser Web Speech API (free; note Chrome sends audio to Google, so use typed/simulated text for sensitive real data, or plug an offline engine such as Vosk/Whisper.cpp into `calls.add_segment`).
* **LLM (optional):** install Ollama (free), `ollama pull llama3.2:1b`, then run with `COPILOT_LLM=ollama` to add clearly-labelled *AI-generated* suggestions. They pass the same redaction, safety filter, dedupe and advisory-only rules. Without it, the product is fully rule-based and deterministic.

## Requirement coverage
All **Must** requirements are implemented and tested unless listed under limitations.
FR-001..006 login/RBAC/idle+absolute expiry/workspace/pause/labels · FR-010..015 events, association, hold/transfer/end, idempotency, manual account select ·
FR-020..025 transcript, confidence flags, redaction before storage · FR-030..034 CRM context, approved-only knowledge, source+version, access tags, expiry ·
FR-040..050 prompts, ranking, dedupe, rationale/source, no fabrication, uncertainty, no auto-action, versioned prompt set, feedback, report ·
FR-060..066 verification gate, verified figures w/ timestamp, dispute/hardship/escalations as *possible* signals, contact restrictions, prohibited-conduct guard ·
FR-070..076 draft summary, extracted commitments with transcript refs, proposed disposition, agent approval, idempotent writeback, retry ·
FR-080..085 admin config, versioning/rollback, audit, metrics, CSV export, emergency disablement ·
NFR-001 (measured: p95 shown on Metrics, typically a few ms), NFR-004 degraded modes, NFR-005/006 server-side authz, NFR-009 idempotency/retry, Sec.8 guardrails, BR-001..010.

Run the 26 automated tests: `python -m unittest discover -s tests -v`.

## Test the signed telephony webhook
`POST /api/telephony/webhook` with headers `X-Timestamp` (epoch seconds) and `X-Signature` = `HMAC-SHA256(secret, timestamp + "." + body)`.
Secret: env `COPILOT_WEBHOOK_SECRET` (default is for dev only). Events: `CallStarted`, `CallConnected`, `TranscriptSegment`, `CallHeld`, `CallResumed`, `CallTransferred`, `CallEnded`. Replays and stale timestamps are rejected.

## Honest limitations (demo vs. production)
* Local PBKDF2 users replace SSO; the CRM and telephony are simulated; SQLite is single-node. Replace `auth.login`, `crm.py`, `sim.py`/webhook feed with real OIDC/CRM/telephony adapters.
* Detection is keyword/regex based, so it is deterministic and explainable but not as flexible as an LLM; expect to tune rules. Knowledge retrieval is TF-IDF, not embeddings.
* Demo knowledge text, scripts and thresholds are **fictional**. Legal/Compliance must approve all real content, retention periods, consent notices and jurisdiction rules (SRS 2.5). Retention/deletion jobs, TLS termination, encryption at rest, SSO, pen-testing, DR and WCAG audit are deployment tasks outside this codebase. Run it behind HTTPS (e.g. a reverse proxy) for anything beyond localhost.
* Never put real customer data in the demo environment.
