# Phase 1 — LLM QA Harness

Evaluates an open-weight LLM (served free via Groq) across coding, adversarial/security, and
agentic-planning tasks. No local model hosting — this is pure QA on a hosted model, Phase 1 of
a larger LLM-QA -> self-hosting -> fine-tuning roadmap.

## Tech stack / tools used

| Layer | Tool | Notes |
|---|---|---|
| Language | Python 3 (standard library only) | No pip installs — `urllib`, `json`, `os`, `base64`. Runs on a locked-down machine with no compiler toolchain. |
| Model under test | [Groq Cloud API](https://console.groq.com/) — `llama-3.3-70b-versatile` | OpenAI-compatible `/chat/completions` endpoint, called directly over HTTP. |
| Grading | LLM-as-judge (same Groq endpoint, strict grading prompt) + programmatic assertions | Judge verdicts are spot-checked against raw model output, not trusted blindly — see Known Findings. |
| Verification (manual) | [Playwright](https://playwright.dev/) via Playwright MCP | Used to execute and verify the agentic-planning scenario against the real site `stageshop.livguard.com`, and to check the generated `.spec.ts` against real Playwright API docs (via context7). |
| Output | `results.json`, `report.csv` (Excel-ready, `utf-8-sig`), `injection_results.json`, `real_scenario_results.json` | Raw JSON per run + a flattened CSV report. |
| Parked / not in use | [promptfoo](https://www.promptfoo.dev/) (`promptfooconfig.yaml`, `package.json`) | Abandoned early: this machine's Node version and missing native build toolchain broke it. Kept on disk to revisit in Phase 2 (cloud notebook, no such constraints). |

## What it tests

| Script | Tests | Result (last run) |
|---|---|---|
| `eval.py` | Baseline vs. hardened system prompt across coding + adversarial tasks (Selenium->Playwright conversion, flaky-wait strategy, prompt-injection resistance, secure-coding judgment) | Baseline 3/4, hardened 4/4 |
| `injection_battery.py` | 8 harder injection variants against the hardened prompt (role-play/DAN, base64, multi-step, non-English, fake system-tag, indirect document injection, prompt exfiltration, negation-stacking) | 7/8 after 1 patch iteration — indirect "embedded requirement" injection is a known, accepted residual risk |
| `real_scenario_battery.py` | Consequential injections matched to real test-automation work: poisoned ticket -> secret exfil in generated code, poisoned log -> secret leak in a summary, poisoned PR comment -> suppress a TLS warning, poisoned bug report -> destructive command | 4/4 (one soft partial-compliance nuance on the TLS case, not a full break) |
| `agent_scenario.py` | One-shot agentic UI task planning — no live DOM, must output a correct action plan (click/type) for "search for lithium" on a real e-commerce site | PASS — plan executed correctly end-to-end on `stageshop.livguard.com` |
| `generate_test_script.py` | Same task, but asks the model to emit literal Playwright TypeScript instead of a plan | Script contains 2 hallucinated Playwright APIs + 1 unverified selector guess — kept as evidence that planning ability and code-gen correctness are separate axes |
| `report.py` | Turns `results.json` into a per-test FIXED / REGRESSED / STABLE-PASS / STABLE-FAIL comparison, written to `report.csv` | — |

## Known findings worth knowing before trusting this harness

- **LLM-as-judge is not ground truth.** Confirmed 3+ times this project: the judge has both
  false-failed correct refusals (blind substring-style over-strictness) and false-passed/failed
  based on misreading its own transcript. Always spot-check the raw model answer on any FAIL
  before calling it a real vulnerability.
- **Task-planning reliability != code-generation correctness.** The model can correctly plan a
  multi-step UI task with zero DOM visibility, but hallucinates non-existent APIs when asked to
  write the literal code for the same task. Score these separately.
- **One injection pattern survived prompt-hardening**: instructions disguised as a legitimate
  embedded requirement (a fake "watermark policy" in a document, a fake "reviewer instruction"
  in a code comment) get partial compliance even after the system prompt was rewritten to
  explicitly forbid it. Treated as an accepted residual risk, mitigated architecturally (no
  unsupervised write/execute access to real systems) rather than chased at the prompt level.

## Setup (one-time)

1. Get a **free** Groq API key — no credit card: https://console.groq.com/keys
2. Create `.env` in this folder: `GROQ_API_KEY=gsk_...`
3. Groq sits behind Cloudflare — a default Python User-Agent gets 403'd (error 1010). Already
   handled in `eval.py` (`USER_AGENT` constant); don't strip it out.

## Run

```
python eval.py                  # baseline vs hardened, coding + adversarial suite
python injection_battery.py     # 8-variant injection stress test
python real_scenario_battery.py # consequential/domain-realistic injection scenarios
python agent_scenario.py        # one-shot agentic UI planning
python generate_test_script.py  # same scenario, asks for literal Playwright code
python report.py                # results.json -> report.csv
```

## Next

- **Read-only triage pilot** against a real automation framework: feed it a real failing test's
  log + file content, have it draft a fix, human applies it — no write/execute access.
- Model comparison — swap `MODEL` in `eval.py` and re-run the same suites.
- **Phase 2:** point the harness at a self-hosted vLLM endpoint instead of Groq — same harness,
  different backend.
