# Apex, NC — Search Requirements for Smart Search & API Aggregation

Scope

- Search residential property listings for Apex and Cary, North Carolina.
- Backend: Python web app (FastAPI) that aggregates listings from external APIs (Zillow, Realtor).

Primary Goals

- Return relevant property listings for given geographic bounds (Apex/Cary).
- Support custom filters: Lot Size > 0.25 acres; East-facing orientation (metadata or description keywords).

Data Sources & Constraints

- Primary: Zillow API (or comparable licensed provider). Secondary: Realtor API.
- APIs may have rate limits, licensing restrictions, and differing schemas.

Required Fields (normalized model)

- id (source id + source)
- address (street, city, state, zip)
- latitude, longitude
- list_price
- lot_size_acres (normalized to acres)
- orientation (if provided)
- description (raw text)
- bedrooms, bathrooms, sqft
- photos (urls)
- source, fetched_at

Filter Semantics

- Lot Size > 0.25 acres: normalize lot size to acres (convert sqft/acre if needed) and apply numeric comparison.
- East-facing: if `orientation`/`facing` metadata exists use it. Otherwise, search `description` and `feature` tags for keywords ("east-facing", "faces east", "eastern exposure", "easternly"). Use case-insensitive matching and word-boundary-aware regex.

Geographic Scope & Querying

- Prefer bounding-box or polygon queries restricted to Apex and Cary city limits.
- If API does not support bbox filtering, fetch regional results and filter by `city` + lat/lon containment in the backend.

Performance & Rate Limiting

- Implement caching of raw API responses for a short TTL (e.g., 5–15 minutes) to reduce repeat calls.
- Use exponential backoff + jitter for retryable errors.
- Respect API provider rate limits; include circuit-breaker to degrade gracefully.

Acceptance Criteria

- API endpoint `/search` returns normalized listings matching filters.
- Unit tests for: lot-size normalization, East-facing keyword detection, bbox/city filtering.
- Integration tests (mocked) exercising at least one provider adapter.
- Documentation: README section describing filter behavior and known limitations.

Security & Secrets

- Store API keys in environment variables and do not commit them.

Notes for Implementation

- Provide adapter interfaces per provider to isolate schema differences.
- Normalize numeric units and dates at ingestion.
- Log raw provider responses at debug level (redact secrets) for troubleshooting.

Contact

- Manager / Product Owner for scope clarifications.
