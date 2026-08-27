# NetSage AI — Helper Prompt Templates

## 1. Follow-Up Diagnosis Prompt

Use this after the initial diagnosis to drill deeper when the root cause is ambiguous or confidence is low.

```
You previously diagnosed this network issue:

Root Cause: {previous_root_cause}
Confidence: {previous_confidence}

The engineer has now run the following additional commands:

{additional_show_output}

Based on this new evidence:
1. Does the new output confirm or contradict the previous diagnosis?
2. If contradicted, what is the revised root cause?
3. Return an updated JSON diagnosis with the same schema.
```

---

## 2. Severity Assessment Prompt

Use this to evaluate the business impact and urgency of a diagnosed fault.

```
Given this network fault diagnosis:

Root Cause: {root_cause}
OSI Layer: {osi_layer}
Affected Scope: {symptom}
Topology: {topology_note}

Assess the severity using this scale:
- Critical: Service outage affecting multiple users/VLANs, security breach, or data loss risk
- High: Single VLAN or subnet unreachable, major feature broken
- Medium: Degraded performance, suboptimal path, partial connectivity
- Low: Cosmetic issue, logging problem, non-urgent management plane issue

Return JSON:
{
  "severity": "Critical | High | Medium | Low",
  "justification": "Why this severity level was chosen",
  "affected_users": "Estimated scope of impact",
  "urgency": "Immediate | Within 1 hour | Within 24 hours | Scheduled maintenance"
}
```

---

## 3. Verification Prompt

Use this after the fix has been applied to verify the issue is resolved.

```
The following fix was applied to resolve a network issue:

Original Symptom: {symptom}
Root Cause: {root_cause}
Fix Applied: {fix_steps}

The engineer has now run these verification commands:

{verification_output}

Analyze the output and determine:
1. Is the original issue resolved? (yes / no / partially)
2. Are there any new issues introduced by the fix?
3. What additional verification steps should be performed?

Return JSON:
{
  "resolved": true | false,
  "verification_evidence": ["Evidence from output confirming fix"],
  "new_issues": ["Any new issues detected, or empty array"],
  "additional_checks": ["Further commands to run for complete verification"]
}
```

---

## 4. Multi-Fault Correlation Prompt

Use this when multiple symptoms suggest a compound or cascading failure.

```
Multiple symptoms have been reported in the same network:

Symptom 1: {symptom_1}
Symptom 2: {symptom_2}
Symptom 3: {symptom_3}

Topology: {topology_note}

Combined show outputs:
{all_show_outputs}

Determine:
1. Are these symptoms caused by the same root cause?
2. If yes, what is the single root cause?
3. If no, rank the faults by severity and suggest fix order.

Return JSON:
{
  "correlated": true | false,
  "root_cause": "Common root cause if correlated",
  "individual_faults": [
    {
      "symptom": "...",
      "root_cause": "...",
      "fix_priority": 1
    }
  ],
  "recommended_fix_order": ["Fix X first because...", "Then fix Y..."]
}
```

---

## 5. Learning Summary Prompt

Use this to generate a learning summary for junior engineers after a case is resolved.

```
A network troubleshooting case has been resolved:

Symptom: {symptom}
Root Cause: {root_cause}
OSI Layer: {osi_layer}
Fix: {fix_steps}

Generate a brief learning summary that a junior network engineer can study:

Return JSON:
{
  "title": "Short descriptive title for this lesson",
  "concept": "The networking concept this case teaches",
  "key_commands": ["Commands that were crucial for diagnosis"],
  "common_mistake": "Why this error is commonly made",
  "prevention_tip": "How to prevent this issue in the future",
  "related_topics": ["Other topics to study"]
}
```
