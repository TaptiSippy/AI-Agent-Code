'''
Scenario: A finance team processes 300 vendor invoices every week. Each invoice must have four fields extracted: 
    - vendor name, 
    - invoice date, 
    - line items, and 
    - total amount. 

After extraction, the fields are written to a database for reconciliation. 
The same four fields are extracted from every invoice, regardless of vendor or format.

'''
import anthropic
import json


anthropic_api_key = "{{ANTHROPIC_API_KEY}}"
client = anthropic.Anthropic(api_key=anthropic_api_key)


def extract_invoice_fields(invoice_text: str) -> dict:
    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=200,
        system=(
            "You are an invoice parser. Extract the following fields from the invoice text "
            "and return them as JSON: vendor_name, invoice_date, line_items (list of strings), total_amount. "
            "Return only the JSON object, no other text."
        ),
        messages=[{"role": "user", "content": invoice_text}]
    )
    for block in response.content:
        if block.type == "text":
            return json.loads(block.text.strip())
    return {}


def run_pipeline(invoices: list[str]) -> list[dict]:
    results = []
    for invoice in invoices:
        fields = extract_invoice_fields(invoice)
        results.append(fields)
    return results

if __name__ == "__main__":
    invoices: list[str] = [
    '"Acme Office Supplies Ltd",2026-12-14,"A4 Printer Paper (x10); Black Ink Cartridges (x4); Ballpoint Pens (x2 boxes)",245.50',
    '"Apex Cloud Hosting",2026-12-15,"Dedicated Server Tier 2 (Monthly); Automated Backup Storage (500GB)",680.00',
    '"Swift Logistics & Freight",2026-12-16,"Express Pallet Delivery (London to Manchester); Fuel Surcharge",192.80',
    '"Thames Valley Catering",2026-12-18,"Client Lunch Buffet (15 guests); Assorted Beverages; Delivery Fee",315.00',
]

    results = run_pipeline(invoices)

    for result in results:
        print(result)
