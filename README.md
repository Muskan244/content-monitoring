# Content Monitoring & Flagging System

A Django REST Framework backend that ingests content, scores it against monitored keywords, and supports a human review workflow with suppression rules.

---

## Setup

**Requirements:** Python 3.10+

```bash
git clone https://github.com/Muskan244/content-monitoring.git
cd content-monitoring

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The server runs at `http://localhost:8000`.

---

## API Endpoints

### POST /keywords/
Create a keyword to monitor.

```bash
curl -X POST http://localhost:8000/keywords/ \
  -H "Content-Type: application/json" \
  -d '{"name": "python"}'

curl -X POST http://localhost:8000/keywords/ \
  -H "Content-Type: application/json" \
  -d '{"name": "django"}'

curl -X POST http://localhost:8000/keywords/ \
  -H "Content-Type: application/json" \
  -d '{"name": "automation"}'

curl -X POST http://localhost:8000/keywords/ \
  -H "Content-Type: application/json" \
  -d '{"name": "data pipeline"}'
```

### GET /keywords/
List all keywords.

```bash
curl http://localhost:8000/keywords/
```

### POST /scan/
Trigger a scan. Loads all mock content items, scores them against every keyword, and creates or resets flags. Returns a summary of what happened.

```bash
curl -X POST http://localhost:8000/scan/
```

Example response:
```json
{"flags_created_or_reset": 7, "suppressed_skipped": 0}
```

### GET /flags/
List all generated flags with keyword, content item, score, and review status.

```bash
curl http://localhost:8000/flags/
```

### PATCH /flags/{id}/
Update the review status of a flag. Accepted values: `pending`, `relevant`, `irrelevant`.

```bash
curl -X PATCH http://localhost:8000/flags/1/ \
  -H "Content-Type: application/json" \
  -d '{"status": "irrelevant"}'
```

---

## Content Source

**Mock dataset** — defined in `monitoring/mock_data.py`. This was chosen to keep the project self-contained with no API keys required. The dataset includes 8 articles covering various topics and is structured to exercise all three scoring tiers.

To switch to a real API, replace the `MOCK_CONTENT` list in `mock_data.py` with fetched records and keep the same dict shape (`title`, `body`, `source`, `last_updated`).

---

## Scoring Logic

| Condition | Score |
|---|---|
| Keyword exactly matches the full title | 100 |
| Keyword is an exact word in the title | 100 |
| Keyword appears as a substring in the title | 70 |
| Keyword appears only in the body | 40 |
| No match | No flag created |

---

## Suppression Logic

The suppression rule is the core business constraint: **a flag marked `irrelevant` must not reappear on future scans unless the underlying content has changed.**

Implementation:
- When a flag is marked `irrelevant`, the current `ContentItem.last_updated` value is saved into `Flag.suppressed_at_last_updated`.
- On each scan, if a flag is `irrelevant`, the scan checks whether `content_item.last_updated > suppressed_at_last_updated`.
- If the content has not changed (`last_updated <= suppressed_at_last_updated`), the flag is skipped.
- If the content has been updated after suppression, the flag is reset to `pending` with the new score.

---

## Project Structure

```
content-monitoring/
├── config/              Django project settings and URLs
├── monitoring/
│   ├── models.py        Keyword, ContentItem, Flag
│   ├── services.py      compute_score, is_suppressed, run_scan
│   ├── serializers.py   Read and write serializers
│   ├── views.py         Thin views delegating to serializers/services
│   ├── urls.py          Endpoint routing
│   └── mock_data.py     Mock content dataset
└── requirements.txt
```

---

## Assumptions & Trade-offs

- **Deduplication:** `unique_together = ('keyword', 'content_item')` on `Flag` prevents duplicate flags for the same pair. A second scan will not create a second flag; it either skips (if suppressed) or leaves the existing flag alone.
- **Score is not updated** on re-scan for flags that are `pending` or `relevant`, since the content has not changed.
- **Mock data is static.** To test that the suppression reset works: update a `ContentItem.last_updated` in the Django admin to a date after the flag was marked irrelevant, then run `POST /scan/` again.
- **No authentication** — out of scope for this assignment.
- **SQLite** is used for local simplicity as recommended.
