# QRIS Settlement Runbook — NusaPay

## Symptom
A merchant reports a QRIS payment stuck at status `processing` for more than 30 minutes.
The customer was charged, but the merchant dashboard still shows `processing`.

## Root cause (known)
The nightly settlement batch (00:00 WIB) occasionally deadlocks the settlement job for a
merchant. The payment is authorised and captured, but the settlement row is never written,
so the status never flips to `settled`. This happens most often after a midnight batch
that processed more than 50,000 transactions.

## Fix (verified, 12 cases)
1. Find the merchant ID from the ticket (format `MCH-XXXX`).
2. Run the settlement re-sync for that merchant: `settlement-resync --merchant <MCH-XXXX>`.
3. Confirm the callback webhook for that payment returns HTTP 200.
4. Check the dashboard: status must flip from `processing` to `settled` within 5 minutes.
5. Reply to the customer: the payment is settled, apologise for the delay.

## Do NOT do this
- Do NOT ask the customer to pay again — the money is already captured.
- Do NOT issue a refund for a stuck settlement; a refund creates a double movement.
- Do NOT restart the whole settlement batch; re-sync only the affected merchant.

## Escalation
If the status does not flip within 15 minutes after the re-sync, escalate to the
payments on-call with the payment ID and the re-sync log.
