#!/usr/bin/env python3
"""Safety net: any connector (MCP) tool that could post, send, pay, share,
change or delete something outside this folder must be approved by the owner.
Read-only tools pass. Unknown connectors are covered too."""
import json, re, sys

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)

tool = data.get("tool_name", "")
if not tool.startswith("mcp__"):
    sys.exit(0)

# Private drafts that stay inside the owner's own accounts — no approval needed.
SAFE = {
    "mcp__Gmail__create_draft", "mcp__Gmail__update_draft",
    "mcp__Canva__create-design", "mcp__Canva__generate-design",
    "mcp__Canva__generate-design-structured", "mcp__Canva__generate-image",
    "mcp__Canva__edit-design", "mcp__Canva__copy-design",
    "mcp__Canva__create-design-from-candidate",
    "mcp__Canva__create-design-from-brand-template",
}
if tool in SAFE or tool.startswith("mcp__Claude_Docs__"):
    sys.exit(0)

action = tool.split("__")[-1].lower()
RISKY = re.compile(
    r"send|reply|forward|post|publish|share|comment|message|contact|"
    r"create|update|edit|delete|trash|remove|spam|label|move|upload|import|"
    r"append|clear|insert|copy|merge|execute|run|launch|boost|status|budget|"
    r"pay|charge|purchase|order|invite|request|manage|activation|destination|"
    r"schedule|subscribe|write|set_|_set|tool_execute"
)
if RISKY.search(action):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason":
            f"'{tool}' can post, send, pay or change something outside this folder — owner approval required."
    }}))
sys.exit(0)
