# Item fields (one object per item in new_items.json)

Dates are always `YYYY-MM-DD`. Leave a field `""` when the emails do not say it. Never invent.

| field | what to put |
|---|---|
| shop | the shop's short name as people say it: `Amazon`, `Zalando`, `H&M`. Must match a key in rules.json to get "about" deadlines. |
| name | the item name as the email writes it |
| size | size if shown (`M`, `38`, `75C`) |
| colour | colour if shown |
| order | order number (kept private, used only to link emails of the same order) |
| state | the LAST thing that happened: `ordered`, `shipped`, `out` (out for delivery), `delivered`, `return_started`, `return_dropped` (parcel handed in), `return_done` (shop confirmed the return), `refunded` (refund email) |
| assumed_delivered | only if it was shipped, has no delivery email, and the expected date is more than 2 days ago: put the expected date here and set state `delivered` |
| shipped | date of the shipping / dispatch email |
| delivered | date of the delivery email |
| expected_from | first day of the delivery window, if a window is given |
| expected | (last) expected delivery day |
| return_started | date the return was requested / registered |
| return_deadline | the last day to send it back, ONLY if an email states it |
| return_how | one short line on how to return it, only if the email says (drop-off place, QR code) |
| return_dropped | date the parcel was handed in for the return |
| closed | date of the refund / return-confirmed email |
| track | tracking number if shown (private) |
| mail | Gmail message id of the latest email about this item (for the Email link on the private page) |
| ordered | date of the order confirmation |
| price | the item's price as a number (`49.95`), the price the person paid, no currency sign |

## Matching emails to items
- An order email can list several items: make one object per item.
- Later emails (shipped, delivered, return, refund) often show the item name or the order number: add their
  dates to the same object, do not make a new one.
- A refund or return email with no item name but the same order number belongs to every item of that order
  that was in a return.
- Cancelled items: leave them out.

## Example
```json
[
  {"shop": "Zalando", "name": "Wool blend coat", "size": "M", "colour": "Camel", "state": "delivered",
   "ordered": "2026-11-02", "shipped": "2026-11-03", "delivered": "2026-11-05", "price": 149.95},
  {"shop": "Amazon", "name": "Wireless headphones", "state": "shipped", "ordered": "2026-11-20",
   "shipped": "2026-11-21", "expected": "2026-11-24", "price": 79.99},
  {"shop": "H&M", "name": "Straight jeans", "size": "28", "state": "refunded", "ordered": "2026-10-20",
   "delivered": "2026-10-23", "return_started": "2026-10-28", "return_dropped": "2026-10-30",
   "closed": "2026-11-06", "price": 39.99}
]
```
