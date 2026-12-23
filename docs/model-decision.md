# Model decision

**Chosen model:** llama3.1 (local, via Ollama), temperature 0.

## Tool calling gate
- Script: `spikes/tool_calling_gate.py`
- Result: 20/20 (100%), threshold: about 90%
- Checked: exactly one tool call, correct tool name, correct arguments

## Why
- Runs locally: no API key and no cost.
- Passed the gate.

## Limitations
- The 20 cases are simple and unambiguous (explicit user IDs and service names).
- Ambiguous tickets, multi-step tool use and prompt injection are not covered yet.
  They will be measured in the evaluation (day 19).