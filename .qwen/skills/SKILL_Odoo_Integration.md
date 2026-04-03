---
name: odoo-integration
description: |
  Odoo accounting integration via JSON-RPC API. Create invoices, manage customers,
  and perform accounting operations. Use for Odoo ERP interactions including
  invoice creation, customer management, and financial data retrieval.
---

# Odoo Integration

Accounting operations via Odoo JSON-RPC API.

## Configuration

```python
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo"
ODOO_USERNAME = "admin"
ODOO_PASSWORD = "admin"
```

## Authentication

Authenticate and get UID for subsequent calls:

```python
import requests

def odoo_authenticate():
    """Authenticate with Odoo and return user ID."""
    url = f"{ODOO_URL}/jsonrpc"
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": "common",
            "method": "authenticate",
            "args": [ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {}]
        },
        "id": 1
    }
    response = requests.post(url, json=payload)
    result = response.json().get("result", {})
    return result.get("uid")

UID = odoo_authenticate()
```

## Create Invoice

Create a customer invoice in Odoo accounting:

```python
def create_invoice(amount, customer_name):
    """
    Create an invoice in Odoo.
    
    Args:
        amount: Invoice amount (float)
        customer_name: Customer name to associate with invoice
    
    Returns:
        Invoice ID if successful, None otherwise
    """
    url = f"{ODOO_URL}/jsonrpc"
    
    # First, find or create the customer
    customer_id = find_or_create_customer(customer_name)
    
    if not customer_id:
        print(f"Failed to find/create customer: {customer_name}")
        return None
    
    # Create invoice
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": "object",
            "method": "execute_kw",
            "args": [
                ODOO_DB,
                UID,
                ODOO_PASSWORD,
                "account.move",
                "create",
                [{
                    "move_type": "out_invoice",
                    "partner_id": customer_id,
                    "invoice_line_ids": [(0, 0, {
                        "name": "Service/Product",
                        "price_unit": amount,
                        "quantity": 1,
                    })]
                }]
            ]
        },
        "id": 2
    }
    
    response = requests.post(url, json=payload)
    result = response.json()
    
    if "result" in result:
        invoice_id = result["result"]
        print(f"Invoice created successfully with ID: {invoice_id}")
        return invoice_id
    else:
        print(f"Error creating invoice: {result.get('error', 'Unknown error')}")
        return None


def find_or_create_customer(customer_name):
    """
    Find existing customer or create new one.
    
    Args:
        customer_name: Name of the customer
    
    Returns:
        Customer ID if found/created, None otherwise
    """
    url = f"{ODOO_URL}/jsonrpc"
    
    # Search for existing customer
    search_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": "object",
            "method": "execute_kw",
            "args": [
                ODOO_DB,
                UID,
                ODOO_PASSWORD,
                "res.partner",
                "search_read",
                [[["name", "=", customer_name]]],
                {"fields": ["id", "name"], "limit": 1}
            ]
        },
        "id": 3
    }
    
    response = requests.post(url, json=search_payload)
    result = response.json()
    
    if "result" in result and len(result["result"]) > 0:
        return result["result"][0]["id"]
    
    # Create new customer
    create_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": "object",
            "method": "execute_kw",
            "args": [
                ODOO_DB,
                UID,
                ODOO_PASSWORD,
                "res.partner",
                "create",
                [{"name": customer_name}]
            ]
        },
        "id": 4
    }
    
    response = requests.post(url, json=create_payload)
    result = response.json()
    
    if "result" in result:
        return result["result"]
    
    return None
```

## Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| action | string | Action to perform (e.g., `create_invoice`) |
| data.amount | float | Invoice amount |
| data.customer | string | Customer name |

## Usage Example

```python
# Skill invocation
action = "create_invoice"
data = {
    "amount": 1500.00,
    "customer": "Acme Corporation"
}

if action == "create_invoice":
    invoice_id = create_invoice(data["amount"], data["customer"])
    if invoice_id:
        print(f"Success: Invoice {invoice_id} created")
    else:
        print("Failed to create invoice")
```

## Common Operations

### Search Invoices

```python
def search_invoices(domain=None):
    """Search for invoices with optional domain filter."""
    url = f"{ODOO_URL}/jsonrpc"
    
    if domain is None:
        domain = []
    
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": "object",
            "method": "execute_kw",
            "args": [
                ODOO_DB,
                UID,
                ODOO_PASSWORD,
                "account.move",
                "search_read",
                [domain],
                {"fields": ["id", "name", "partner_id", "amount_total", "state"]}
            ]
        },
        "id": 5
    }
    
    response = requests.post(url, json=payload)
    return response.json().get("result", [])
```

### Confirm Invoice

```python
def confirm_invoice(invoice_id):
    """Post/confirm an invoice."""
    url = f"{ODOO_URL}/jsonrpc"
    
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": "object",
            "method": "execute_kw",
            "args": [
                ODOO_DB,
                UID,
                ODOO_PASSWORD,
                "account.move",
                "action_post",
                [[invoice_id]]
            ]
        },
        "id": 6
    }
    
    response = requests.post(url, json=payload)
    return response.json()
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication fails | Verify db, username, password are correct |
| Customer not found | Check customer name spelling or create new customer |
| Invoice creation fails | Ensure Odoo accounting module is installed |
| Connection refused | Verify Odoo server is running on localhost:8069 |
| Permission denied | Check user has accounting access rights |

## Verification

Test connection to Odoo:

```bash
curl -X POST http://localhost:8069/jsonrpc \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
      "service": "common",
      "method": "authenticate",
      "args": ["odoo", "admin", "admin", {}]
    },
    "id": 1
  }'
```

Expected: `{"jsonrpc": "2.0", "id": 1, "result": {"uid": <number>}}`
