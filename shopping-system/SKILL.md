---
name: shopping-system
description: Builds and operates the Mono Shop catalog, cart, checkout, orders, and admin desk. Use when the user asks to complete a shopping system, add products, place orders, or run the storefront.
---

# Shopping system workflow

1. Read `references/storefront.md`.
2. Confirm the catalog:

```bash
python Cursor_Example.py catalog
python Cursor_Example.py product --id ceramic-mug
```

3. Add to cart, then checkout:

```bash
python Cursor_Example.py cart-add --user buyer@shop.test --product ceramic-mug --qty 1
python Cursor_Example.py checkout --user buyer@shop.test --firstname Ada --lastname Buyer --address "1 Market St" --city Taipei
```

4. Or run the skill script:

```bash
node .cursor/skills/shopping-system/scripts/place-order.js --user buyer@shop.test --product ink-notebook
```

5. Owner fulfills; buyer confirms receipt:

```bash
python Cursor_Example.py pack --id ORDER_ID --admin admin@shop.test
python Cursor_Example.py ship --id ORDER_ID --admin admin@shop.test --note "box 4"
python Cursor_Example.py receive --id ORDER_ID --user buyer@shop.test
```

6. Open the storefront (buyer `/shop`, owner `/admin`):

```bash
python Cursor_Example.py serve --port 5000
```

## Checklist

- [ ] JSON keys are lowercase
- [ ] Checkout includes `firstname`
- [ ] Stock dropped after a paid order
- [ ] Status moves paid → packed → shipped → received
- [ ] Owner desk shows payments, inventory, deliveries, activity
