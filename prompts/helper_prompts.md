# NetSage AI Helper Prompts

This file contains auxiliary prompts used by the NetSage AI platform for secondary verification, remediation validation, and technical explanations.

---

## 1. Post-Remediation Verification Prompt (`verify_fix_prompt.md`)

```markdown
You are a Cisco Network Verification Engineer.
Given the original network failure symptom:
- Symptom: {symptom}
- Target Device: {target_device}
- Proposed Fix Commands:
{deployed_fix}

Generate a concise 3-step post-deployment verification checklist for the network operator in Cisco Packet Tracer:
1. Exact CLI verification command to run (e.g. `ping`, `show ip route`, `show ip int brief`).
2. Expected output pattern that confirms resolution.
3. Fallback rollback command in case the issue persists.
```

---

## 2. Operator CLI Explanation Prompt (`explain_cli_prompt.md`)

```markdown
You are a Cisco CCNA instructor.
Explain each line of the proposed remediation commands in simple terms for junior network engineers:
{fix_steps}

Format as a markdown table with columns:
| Command | Mode | Explanation / Purpose |
```

---

## 3. Human Override Analysis Prompt (`override_eval_prompt.md`)

```markdown
Analyze the difference between the AI diagnosis and the Human Operator override:
- Original AI Diagnosis: {ai_root_cause}
- Human Override: {human_notes}
- Deployed Fix: {deployed_fix}

Provide:
1. Root cause category of AI failure (e.g. Missing Context, Rule Conflict, Wildcard Hallucination, Incomplete CLI Output).
2. Proposed prompt adjustment or regex rule update to prevent recurrence.
```
