# Changelog

All notable changes to this project are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · Versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Added
- Sign-up, log in and log out; email unique and case-insensitive.
- Closet: clothing items with category, colour, pattern, formality, fabric, seasons, brand,
  price, purchase date, size and fit notes; retire items without losing history.
- Photos re-encoded to 1000 px WebP on upload, stripping EXIF/GPS metadata.
- Daily outfit log: tap-to-pick items, occasion, weather, 1–5 rating and notes;
  several outfits per day; edit and delete.
- Today page with logging streak; history page; times worn and last worn on each item.
- `seed_demo` command for a local demo account.

### Security
- Every query scoped to the signed-in user; other users' items and logs return 404.
- Outfit forms accept only the user's own items.
