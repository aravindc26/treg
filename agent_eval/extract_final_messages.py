"""Save each subagent's final message to the user, word for word, from its transcript.

    python3 agent_eval/extract_final_messages.py <agents.tsv> <transcripts dir> <out dir>

agents.tsv has `<run>\t<agent id>` per line. The final message is the agent's last
SubagentHandback report, or else its last assistant text.
"""
import json
import sys
from pathlib import Path

agents, tdir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
for line in agents.read_text().splitlines():
    run, aid = line.split("\t")
    final = None
    for raw in (tdir / f"{aid}.output").read_text().splitlines():
        msg = json.loads(raw).get("message") or {}
        if msg.get("role") != "assistant" or not isinstance(msg.get("content"), list):
            continue
        for part in msg["content"]:
            if part.get("type") == "tool_use" and part.get("name") == "SubagentHandback":
                inp = part.get("input") or {}
                final = next((v for v in inp.values() if isinstance(v, str) and len(v) > 40), final)
            elif part.get("type") == "text" and part.get("text", "").strip():
                final = part["text"]
    (out / f"{run}.final.md").write_text((final or "(no final message)").strip() + "\n")
    print(run, len(final or ""))
