"""Bounded Food Standards Agency pagination; partial coverage is explicit."""
import os
import time
from threading import Lock

_LOCK = Lock()


def collect(fetch, authority_id, headers):
    max_pages = max(1, min(30, int(os.getenv("FSA_MAX_PAGES", "10"))))
    deadline = time.monotonic() + 12
    rows, seen = [], set()
    total = None
    stable = True
    notes = []
    with _LOCK:
        for page in range(1, max_pages + 1):
            if page > 1 and time.monotonic() >= deadline:
                notes.append("Stopped at the retrieval time budget.")
                break
            try:
                data = fetch("https://api.ratings.food.gov.uk/Establishments",
                             {"localAuthorityId": authority_id, "pageSize": 200,
                              "pageNumber": page}, headers)
                batch = data["establishments"]
                if not isinstance(batch, list) or not all(isinstance(x, dict) for x in batch):
                    raise ValueError("Invalid establishment collection")
                reported = data.get("meta", {}).get("totalCount")
                if reported is not None:
                    reported = int(reported)
                    if reported < 0:
                        raise ValueError("Invalid total count")
            except (ValueError, KeyError, TypeError, AttributeError):
                if not rows:
                    raise ValueError("Food provider unavailable or returned invalid data.")
                notes.append("A subsequent provider page failed; earlier records retained.")
                break
            if page == 1:
                total = reported
            elif total != reported:
                stable = False
            before = len(rows)
            for item in batch:
                ident = item.get("FHRSID")
                if ident is not None:
                    ident = str(ident)
                    if ident in seen:
                        stable = False
                        continue
                    seen.add(ident)
                else:
                    stable = False
                rows.append(item)
            if total is not None and len(rows) >= total:
                break
            if not batch or len(rows) == before:
                break
        else:
            notes.append("Stopped at the configured page limit.")
    complete = stable and total is not None and len(rows) == total
    if complete:
        notes.append("Retrieved the reported total of unique establishments; provider data may change between pages.")
    else:
        notes.append("Partial or unverified coverage; not a representative sample or a complete borough census.")
    notes.append("Food establishments are not all businesses; ratings can change.")
    return rows, total, notes
