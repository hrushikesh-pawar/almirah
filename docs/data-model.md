# Data model (v0.0.1)

```
User (custom, accounts.User)
 │ 1
 │
 ├──< Item                      one row per piece of clothing
 │     owner → User
 │     name, category, colour, pattern
 │     brand, price (INR), purchase_date
 │     fabric, suits_summer / suits_monsoon / suits_winter, formality
 │     size, fit_notes, photo (WebP), retired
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
- Items are **retired**, not deleted, when donated or worn out, so old outfit logs keep their history.
- Wear counts are derived from `OutfitLog.items`, never stored, so they can't drift out of sync.
