# 4. Garment type drives role and tradition; formality is one scale

Date: 2026-11-30
Status: accepted

## Context
A stylist review of the v0.0.1 data model found three problems for an Indian man's wardrobe:
1. "Set / one-piece" mixed a garment's role in an outfit with what the garment is. Outfit
   rules need the type: a churidar pairs with a kurta, not a blazer.
2. "Ethnic / festive" was one formality level, but a cotton college kurta is casual and a silk
   Diwali kurta is festive. Tradition (Indian or Western) and formality are separate axes.
3. There was no fit status or condition, which a wardrobe audit (keep / alter / repair / retire)
   needs.

## Decision
- The user picks a **garment type** (39 types in five groups). **Role** (top, bottom, layer,
  footwear, accessory) and **tradition** (Indian, Western) are derived from it. Role is stored
  so the closet can filter by it; tradition is computed.
- **Formality** is one ordered scale: sports, casual, smart casual, formal, occasion.
- New fields: secondary colour, fit status, condition, care. Fabric gains viscose, modal and an
  explicit "Unknown" (not knowing is different from not answering).
- Existing rows are converted by the migration, not dropped.

## Options considered
- **User picks role and type separately**: more taps, and the two can contradict each other.
- **Tradition as a user field**: allows "Indo-Western", but that describes an outfit (kurta +
  jeans), not a single garment. Revisit if real items need it.
- **Free-text garment type**: flexible, but suggestions can't reason over free text.

## Consequences
- Adding a garment is a one-line change to `GARMENT_TYPES`.
- Outfit suggestions (v0.2) can use role, tradition, formality, season and fit status.
- The closet lists items head to toe (tops first), not alphabetically by role.
