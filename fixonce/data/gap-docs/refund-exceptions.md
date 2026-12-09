# Refund Exceptions — NusaPay

## Refund to a different bank account
A customer may ask for the refund to go to a DIFFERENT bank account than the one
they paid from. This is allowed only when:
1. The original payment was made from a bank account that is now closed (customer
   provides a closure letter or a bank statement showing the account is closed), OR
2. The customer paid in cash at a retail outlet (Indomaret/Alfamart) — there is no
   account to refund to, so the refund goes to the account the customer names.

## Steps
1. Verify the original transaction and its status (`settled`).
2. Ask the customer for the new account number + bank name + account holder name.
3. Verify the account holder name matches the customer name on the transaction.
4. Approve the refund with "different account" selected in the dashboard.
5. The refund settles in 2x24 hours (one extra day for the manual verification).

## Never do this
- Never refund to a different person's account without a closure letter.
- Never refund to an e-wallet when the original payment was by bank transfer.
