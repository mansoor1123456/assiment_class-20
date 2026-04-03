---
name: hitl-approval
description: |
  Human-in-the-Loop approval workflow for sensitive actions. Creates approval
  request files, monitors Approved/Rejected folders, and triggers actions
  only after human confirmation. Use for payments, email sends, and other
  critical operations.
---

# Human-in-the-Loop (HITL) Approval

Safe approval workflow for sensitive AI actions.

## Folder Structure

```
AI_Employee_Vault/
├── Pending_Approval/    # Awaiting human decision
├── Approved/            # Approved actions (auto-executed)
├── Rejected/            # Rejected actions (logged)
└── Logs/
    └── approvals.log    # Audit trail
```

## Workflow

1. **AI detects sensitive action** → Creates file in `Pending_Approval/`
2. **Human reviews** → Reads file, evaluates request
3. **Human decides:**
   - **Approve:** Move file to `Approved/`
   - **Reject:** Move file to `Rejected/`
4. **Orchestrator detects move** → Executes or logs action

## Approval File Format

```markdown
---
type: approval_request
action: send_email
to: client@example.com
subject: Invoice #123
amount: 500.00
created: 2026-01-07T10:30:00Z
expires: 2026-01-08T10:30:00Z
status: pending
---

## Details

Description of the action...

## To Approve
Move this file to /Approved folder

## To Reject
Move this file to /Rejected folder
```

## Scripts

| Script | Purpose |
|--------|---------|
| `approval_watcher.py` | Monitor folders |
| `approval_executor.py` | Execute approved actions |

## Usage

### Start Approval System
```bash
python scripts/approval_watcher.py
```

### Create Approval Request (from code)
```python
from approval_manager import ApprovalManager

manager = ApprovalManager()
manager.create_request(
    action="send_email",
    to="client@example.com",
    subject="Invoice",
    body="..."
)
```

## Approval Thresholds

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Email send | Known contacts | New contacts, bulk |
| Payments | < $50 recurring | All new, > $100 |
| Social posts | Scheduled | Replies, DMs |

## Audit Log

All approvals logged to `Logs/approvals.log`:
```json
{
  "timestamp": "2026-01-07T10:30:00Z",
  "action": "send_email",
  "decision": "approved",
  "decided_by": "human",
  "file": "EMAIL_APPROVAL_..."
}
```
