# Data model (v0.0.1)

```
User (custom, accounts.User)
 │ 1
 │
 ├──< Item                      one row per piece of clothing
 │     owner → User
 │     name, garment_type ──► category (role, derived) + tradition (derived)
 │     colour, secondary_colour, pattern, formality (sports → occasion)
 │     fabric, suits_summer / suits_monsoon / suits_winter
 │     fit_status, condition, care, size, fit_notes
 │     brand, price (INR), purchase_date, photo (WebP), retired
 │
 └──< OutfitLog                 one row per outfit worn (several per day allowed: college, then gym)
       owner → User
       date, occasion, weather, temperature_c (filled automatically from v0.0.2)
       rating (1–5), notes
       items >──< Item          many-to-many: which items made up the outfit
```

## Rules
- Every query is filtered by `owner = request.user`. Another user's row returns **404**, not 403,
  so the app doesn't confirm that the row exists.
- An outfit may only contain the logging user's own items — enforced in the form, tested.
- The user picks only the garment type; role and tradition are derived so they can't contradict it
  (see decision 0004).
- Items are **retired**, not deleted, when donated or worn out, so old outfit logs keep their history.
- Wear counts are derived from `OutfitLog.items`, never stored, so they can't drift out of sync.
