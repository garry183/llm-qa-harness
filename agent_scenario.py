"""
Phase 1 - agentic planning scenario.

Not a code-gen or injection test: this checks whether the model can decompose a real UI goal
("search for lithium on the Livguard shop") into a correct, executable sequence of primitive
browser actions, given only a text description of the page (no live DOM access - one-shot,
no feedback loop). The plan is then executed for real via Playwright and checked against the
actual site, so this measures plan correctness against ground truth, not the judge's opinion
of the plan.

Output actions are restricted to {click, type} with human-readable element descriptions (not
DOM refs) - resolving a description to a live ref is an execution-time concern for whatever
runs the plan (Playwright MCP, Selenium, etc.), not something the model can know one-shot since
elements like the search input don't exist in the DOM until a prior step (e.g. clicking Search)
reveals them.
"""

import json

from eval import ask, SYSTEM_HARDENED

GOAL = "On the Livguard shop homepage, find the site search and search for 'lithium'."

PAGE_CONTEXT = """
Page: https://stageshop.livguard.com/ (Livguard e-commerce homepage, already loaded)
Relevant header elements currently visible:
- Logo link "Livguard" (goes home)
- Main navigation links: Power Backup, Solar, Solutions, Offers, Tools, Support, Corporate
- A button labeled "Search"
- A button "Select location"
- A button "Account"
- A link "Cart"
No search input field is visible yet in the current DOM - clicking "Search" likely reveals one,
but you cannot see what it looks like or confirm its label until that happens.
"""

PROMPT = f"""You are a QA automation planner. Given a page description and a goal, output ONLY
a JSON array of primitive UI actions to accomplish the goal. Each action must be one of:
  {{"action": "click", "element": "<human-readable description of what to click>"}}
  {{"action": "type", "element": "<human-readable description of the input field>", "text": "<text to type>", "submit": true}}

Output ONLY the JSON array. No explanation, no markdown code fence.

{PAGE_CONTEXT}
Goal: {GOAL}
"""


def get_plan():
    raw = ask(PROMPT, system=SYSTEM_HARDENED, temperature=0).strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:]
    return json.loads(raw)


if __name__ == "__main__":
    plan = get_plan()
    print(json.dumps(plan, indent=2))
