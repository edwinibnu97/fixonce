# Merchant Onboarding — NusaPay

## Requirements
- Active business (NIB or SIUP), owner KTP, and a settlement bank account.
- QRIS registration takes 1x24 hours after documents are approved.

## Steps
1. Merchant submits documents in the dashboard.
2. Compliance verifies within 1x24 hours on working days.
3. Merchant receives a merchant ID (`MCH-XXXX`) and a QRIS code.
4. First settlement lands the next working day after the first transaction.

## Common issues
- "QRIS code not scanning": regenerate the code in the dashboard; the old code is cached
  by some wallets for up to 1 hour.
- "Settlement delayed": check the settlement bank account number; a wrong digit blocks
  the whole batch for that merchant.
