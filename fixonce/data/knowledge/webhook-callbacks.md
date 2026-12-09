# Webhook Callbacks — NusaPay

## Contract
- NusaPay sends a POST to the merchant callback URL on every status change.
- The merchant server MUST answer HTTP 200 within 5 seconds.
- If the callback fails, NusaPay retries 3 times (after 1, 5, and 15 minutes), then marks
  the delivery `failed` and stops.

## Debugging
- Check the callback log in the dashboard: Developers > Webhooks > Delivery log.
- A `failed` delivery with HTTP 0 means the merchant server never answered (timeout or
  DNS). A 4xx/5xx means the merchant endpoint rejected the payload.
- Re-send a failed delivery from the delivery log; do not ask the customer to re-pay.
