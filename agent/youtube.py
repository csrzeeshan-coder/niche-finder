"""YouTube Data API v3, public data only."""
import os, re, time
import requests

BASE = os.environ.get("YT_BASE", "https://www.googleapis.com/youtube/v3")


class QuotaOver(Exception):
    pass


def get(path, **params):
    key = os.environ.get("YT_API_KEY")
    if not key:
        raise SystemExit("YT_API_KEY secret nahi mila. README, Step 3 dekhein.")
    for attempt in range(4):
        try:
            r = requests.get(f"{BASE}/{path}", params=params, headers={"X-Goog-Api-Key": key}, timeout=60)
        except requests.RequestException:
            time.sleep(2 ** attempt)
            continue
        if r.status_code == 200:
            return r.json()
        reason = ""
        try:
            reason = r.json()["error"]["errors"][0].get("reason", "")
        except (ValueError, KeyError, IndexError, TypeError):
            pass
        if reason in ("quotaExceeded", "dailyLimitExceeded") or (r.status_code == 429 and attempt == 3):
            raise QuotaOver(reason or "429")
        if r.status_code in (429, 500, 502, 503) or reason in ("rateLimitExceeded", "userRateLimitExceeded"):
            time.sleep(2 ** (attempt + 1))
            continue
        if r.status_code in (400, 401) or reason in ("accessNotConfigured", "forbidden", "ipRefererBlocked"):
            raise SystemExit(f"YouTube key kaam nahi kar rahi: HTTP {r.status_code} {r.text[:300]}")
        return {}                      # deleted playlist, comments switched off, and so on
    return {}


def by_ids(path, ids, part):
    ids = list(ids)
    for i in range(0, len(ids), 50):
        yield from get(path, part=part, id=",".join(ids[i:i + 50]), maxResults=50).get("items", [])


def seconds(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", iso or "")
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s


def uploads(playlist, pages=2):
    """Latest uploads (up to 100) with statistics."""
    ids, token = [], None
    for _ in range(pages):
        extra = {"pageToken": token} if token else {}
        d = get("playlistItems", part="contentDetails", playlistId=playlist, maxResults=50, **extra)
        ids += [i["contentDetails"]["videoId"] for i in d.get("items", [])]
        token = d.get("nextPageToken")
        if not token:
            break
    out = []
    for v in by_ids("videos", ids, "snippet,statistics,contentDetails,status"):
        sn = v["snippet"]
        if sn.get("liveBroadcastContent", "none") != "none":
            continue
        out.append({"id": v["id"], "title": sn["title"], "published": sn["publishedAt"],
                    "views": int(v.get("statistics", {}).get("viewCount", 0)),
                    "likes": int(v.get("statistics", {}).get("likeCount", 0)),
                    "comments": int(v.get("statistics", {}).get("commentCount", 0)),
                    "seconds": seconds(v["contentDetails"].get("duration")),
                    "kids": bool(v.get("status", {}).get("madeForKids")),
                    "lang": (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "").lower()})
    return out, token is None


def comments(video, n=15):
    try:
        d = get("commentThreads", part="snippet", videoId=video, order="relevance", maxResults=n, textFormat="plainText")
    except QuotaOver:
        return []
    return [i["snippet"]["topLevelComment"]["snippet"]["textDisplay"][:220] for i in d.get("items", [])]
