"""Self-contained offline interactive HTML Studio."""

from __future__ import annotations

import json
from typing import Any

from .config import canonical_bytes, validate_scenario
from .reports import MAX_REPORT, json_text
from .traces import replay


def _script_safe_json(value: Any) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return (
        encoded.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def render_studio(scenario: dict[str, Any], report: dict[str, Any]) -> str:
    scenario = validate_scenario(scenario)
    witnesses: dict[tuple[str, ...], dict[str, Any]] = {}
    labels: dict[tuple[str, ...], list[str]] = {}
    candidates = []
    if report["first_terminal"] is not None:
        candidates.append(("first terminal", report["first_terminal"]))
    candidates.extend((rule["id"], rule["witness"]) for rule in report["rules"] if rule["witness"] is not None)
    for label, trace in candidates:
        key = tuple(json.dumps(action, sort_keys=True, separators=(",", ":")) for action in trace["actions"])
        if key not in witnesses:
            replayed = replay(scenario, trace)
            witnesses[key] = {"actions": trace["actions"], "frames": replayed["frames"]}
            labels[key] = []
        labels[key].append(label)
    entries = [
        {"labels": labels[key], **witnesses[key]}
        for key in witnesses
    ]
    payload = {"scenario": scenario, "audit": report, "witnesses": entries}
    if len(canonical_bytes(payload)) > MAX_REPORT:
        raise ValueError("Studio payload exceeds 4 MiB")
    safe = _script_safe_json(payload)
    # All user-controlled text is rendered by DOM textContent in the script.
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Recovery Cartographer Studio</title>
<style>
body{{font:16px system-ui,sans-serif;max-width:72rem;margin:auto;padding:1rem;color:#17202a}}
header,.panel{{border:1px solid #ccd3da;border-radius:.5rem;padding:1rem;margin:1rem 0}}
.controls{{display:flex;gap:.6rem;flex-wrap:wrap;align-items:center}}button,select,input{{font:inherit;padding:.45rem}}
table{{border-collapse:collapse;width:100%;margin:.5rem 0}}th,td{{border:1px solid #ccd3da;padding:.4rem;text-align:left}}
@media(max-width:40rem){{body{{padding:.5rem}}table{{font-size:.9rem}}}}
</style></head><body>
<header><h1 id="title"></h1><p id="summary"></p><p id="status" role="status"></p></header>
<section class="panel" aria-labelledby="workflow-heading"><h2 id="workflow-heading">Workflow</h2>
<ol id="workflow"></ol><p id="dependencies"></p></section>
<section class="panel" aria-labelledby="rules-heading"><h2 id="rules-heading">Invariant checks</h2><ul id="rules"></ul></section>
<section class="panel" aria-labelledby="witness-heading"><h2 id="witness-heading">Counterexample and witness explorer</h2>
<label for="witness">Select witness</label> <select id="witness"></select>
<div class="controls"><button id="previous" type="button">Previous</button><button id="next" type="button">Next</button>
<button id="reset" type="button">Reset</button><label for="position">Step</label>
<input id="position" type="range" min="0" max="0" value="0"></div>
<p id="action"></p><p id="frame-status"></p><table><caption>Durable step state</caption>
<thead><tr><th scope="col">Step</th><th scope="col">Done</th><th scope="col">Applied</th><th scope="col">Reversed</th><th scope="col">Net</th></tr></thead>
<tbody id="steps"></tbody></table></section>
<script id="payload" type="application/json">{safe}</script>
<script>
"use strict";
(() => {{
const data = JSON.parse(document.getElementById("payload").textContent);
const byId = id => document.getElementById(id);
const put = (id, value) => {{ byId(id).textContent = String(value); }};
const make = (tag, text) => {{ const node = document.createElement(tag); node.textContent = text; return node; }};
put("title", data.scenario.title);
put("summary", `${{data.audit.verdict}}; complete=${{data.audit.complete}}; states=${{data.audit.states}}; edges=${{data.audit.edges}}; crashes≤${{data.audit.max_crashes}}`);
put("status", data.audit.complete ? "Bounded exploration complete." : `Incomplete at ${{data.audit.limit}} cap; no global safety conclusion.`);
const workflow = byId("workflow");
for (const step of data.scenario.steps) {{
  const item = make("li", `${{step.label}} — ${{step.protocol}}`);
  workflow.appendChild(item);
}}
put("dependencies", data.scenario.steps.map(step => `${{step.id}} depends on ${{step.depends_on.join(", ") || "none"}}`).join(" · "));
const ruleList = byId("rules");
for (const rule of data.audit.rules) {{
  ruleList.appendChild(make("li", `${{rule.id}} (${{rule.when}}): ${{rule.violating_states}} violating states`));
}}
const select = byId("witness");
for (let index = 0; index < data.witnesses.length; index += 1) {{
  const option = make("option", data.witnesses[index].labels.join(", "));
  option.value = String(index);
  select.appendChild(option);
}}
const range = byId("position");
let current = 0;
function show() {{
  const witness = data.witnesses[Number(select.value)];
  if (!witness) {{
    put("action", "No witness available.");
    put("frame-status", data.audit.first_terminal ? "Terminal witness unavailable." : "No terminal or rule witness was observed.");
    byId("steps").replaceChildren();
    range.max = "0"; range.value = "0";
    return;
  }}
  const frame = witness.frames[current];
  range.max = String(witness.frames.length - 1);
  range.value = String(current);
  put("action", frame.action ? `${{frame.action.kind}}(${{frame.action.step || "—"}})` : "Initial state");
  put("frame-status", `phase=${{frame.state.phase}}; active=${{frame.state.active || "none"}}; crashes=${{frame.state.crashes}}; violations=${{frame.violations.join(", ") || "none"}}; ${{frame.index === witness.frames.length - 1 && data.audit.first_terminal && frame.state.phase === "idle" && frame.state.done.length === data.scenario.steps.length ? "terminal" : "nonterminal"}}`);
  const body = byId("steps");
  body.replaceChildren();
  for (const step of data.scenario.steps) {{
    const row = document.createElement("tr");
    const name = make("th", step.label);
    name.scope = "row";
    row.appendChild(name);
    const values = [frame.state.done.includes(step.id) ? "yes" : "no", frame.state.applied[step.id], frame.state.reversed[step.id], frame.state.applied[step.id] - frame.state.reversed[step.id]];
    for (const value of values) row.appendChild(make("td", String(value)));
    body.appendChild(row);
  }}
}}
select.addEventListener("change", () => {{ current = 0; show(); }});
range.addEventListener("input", () => {{ current = Number(range.value); show(); }});
byId("previous").addEventListener("click", () => {{ current = Math.max(0, current - 1); show(); }});
byId("next").addEventListener("click", () => {{ const witness = data.witnesses[Number(select.value)]; current = Math.min(witness ? witness.frames.length - 1 : 0, current + 1); show(); }});
byId("reset").addEventListener("click", () => {{ current = 0; show(); }});
show();
}})();
</script></body></html>
"""
