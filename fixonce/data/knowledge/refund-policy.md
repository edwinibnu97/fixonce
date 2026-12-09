# Refund Policy — NusaPay QRIS

## SLA
- QRIS refunds are approved by support, then settle to the customer within 1x24 hours.
- The refund callback webhook must return HTTP 200, otherwise the refund stays `pending`.

## Steps to approve a refund
1. Verify the original transaction exists and is in status `settled` (never refund a
   payment that is still `processing` — fix the settlement first).
2. Approve the refund in the merchant dashboard: Payments > select transaction > Refund.
3. Confirm the refund callback returns HTTP 200.
4. Tell the customer the refund will arrive within 1x24 hours.

## Common failure
A refund approved while the original payment is still `processing` will fail silently.
Always check the settlement status first.
