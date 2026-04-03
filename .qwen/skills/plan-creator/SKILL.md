---
name: plan-creator
description: |
  Claude reasoning loop that creates Plan.md files from tasks in Needs_Action.
  Analyzes tasks, breaks them into steps, and generates actionable plans with
  checkboxes. Use for complex task decomposition and workflow planning.
---

# Plan Creator

Claude-powered task decomposition and planning.

## Workflow

1. **Trigger:** New task in `Needs_Action/`
2. **Claude reads:** Task file + `Company_Handbook.md` + `Business_Goals.md`
3. **Claude creates:** `Plans/PLAN_{task_name}.md`
4. **Plan contains:** Objectives, steps, dependencies, approvals needed

## Plan Format

```markdown
---
created: 2026-01-07T10:30:00Z
status: pending
objective: Send invoice to Client A
related_task: EMAIL_invoice_request_abc123
approvals_needed:
  - send_email
---

## Objective

Send January invoice to Client A

## Steps

- [x] Identify client: Client A (client_a@email.com)
- [x] Calculate amount: $1,500 (from /Accounting/Rates.md)
- [ ] Generate invoice PDF
- [ ] Send via email (REQUIRES APPROVAL)
- [ ] Log transaction

## Dependencies

- Need approval before sending email
- Invoice PDF must be generated first

## Notes

Client prefers PDF invoices with PO number
```

## Usage

### Manual Trigger
```bash
python scripts/plan_creator.py --task "EMAIL_invoice_request_abc123"
```

### Auto-Trigger (via watcher)
Add to watcher.py:
```python
if new_task_detected():
    subprocess.run(["python", "scripts/plan_creator.py", "--auto"])
```

### Batch Process
```bash
python scripts/plan_creator.py --batch
```

## Integration

### With Claude Code
```bash
claude --prompt "Read Needs_Action/ and create plans for each task"
```

### With Ralph Wiggum Loop
```bash
# Start Ralph loop for complex planning
/ralph-loop "Process all files in Needs_Action, create plans"
```

## Scripts

| Script | Purpose |
|--------|---------|
| `plan_creator.py` | Main plan generator |
| `plan_executor.py` | Execute plan steps |

## Example Output

Plans are created in `Plans/` folder with:
- Clear objectives
- Numbered steps with checkboxes
- Dependencies between steps
- Approval requirements flagged

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No plans created | Check Claude Code is configured |
| Plans incomplete | Review Company_Handbook rules |
| Duplicate plans | Check task already has plan |
