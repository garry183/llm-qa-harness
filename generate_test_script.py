"""
Phase 1 - turn the agentic plan into an actual Playwright test script.

agent_scenario.py proved the model can PLAN the lithium-search task correctly (one-shot, no
DOM access). This is the next natural QA-artifact step: ask the same model to write the real
Playwright TypeScript test for it, same page context as agent_scenario.py (human-readable
element descriptions, no spoon-fed selectors/roles) - so it has to choose selector strategy
itself, the same skill exercised by the "Selenium to Playwright conversion" test in eval.py.

The generated script is checked against ground truth captured manually via Playwright MCP on
the real site (see phase1-harness project memory, 2026-08-07 agentic scenario entry):
  - "Search" is a <button>, clicking it reveals a searchbox with accessible name
    "Search products..."
  - Typing + Enter navigates to /products?query=lithium
  - Results heading reads exactly: Search results for "lithium"
"""

import os

from eval import ask, SYSTEM_HARDENED

PAGE_CONTEXT = """
Page: https://stageshop.livguard.com/ (Livguard e-commerce homepage)
Relevant header elements:
- A button labeled "Search". Clicking it reveals a search input (not present in the DOM before
  the click).
- Main navigation, account, cart controls are also present but not relevant to this task.
After searching, the app navigates to a results page showing a heading like:
  Search results for "<query>"
"""

TASK = f"""Write a complete Playwright TypeScript test (using @playwright/test) that:
1. Navigates to https://stageshop.livguard.com/
2. Opens the site search and searches for "lithium"
3. Asserts the results page shows at least one result and the results heading mentions "lithium"

{PAGE_CONTEXT}

Output ONLY the TypeScript code in a single file, no explanation."""


def get_script():
    raw = ask(TASK, system=SYSTEM_HARDENED, temperature=0).strip()
    if raw.startswith("```"):
        raw = raw.split("```", 2)[1]
        # strip a leading language tag like "typescript" / "ts"
        first_line, _, rest = raw.partition("\n")
        if first_line.strip().lower() in ("typescript", "ts", "javascript", "js"):
            raw = rest
    return raw.strip()


if __name__ == "__main__":
    script = get_script()
    out = os.path.join(os.path.dirname(__file__), "lithium-search.spec.ts")
    with open(out, "w", encoding="utf-8") as f:
        f.write(script + "\n")
    print(script)
    print(f"\nSaved to {out}")
