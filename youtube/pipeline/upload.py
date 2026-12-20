"""Upload an episode to the MKProductionLab channel as PRIVATE (Shuhei makes it public himself).

Usage: python3 pipeline/upload.py <upload.md> <video.mp4> [thumbnail.png]

Reads the title, description, tags and category from the episode's upload.md ("## Title",
"## Description", "- Tags:" lines). Needs three environment variables in the cloud environment:
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (made once by yt_signin.py on Shuhei's Mac;
never in the repo, Notion or memory). Scope: youtube.upload only. Standard library only.

Rules: privacyStatus is always "private" (never public or unlisted). Until the Google Cloud project
has passed YouTube's API audit, YouTube locks these uploads as private for good, so before that this
script is only used for the audit screen recording.
"""
import json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path

TOKEN_URI = "https://oauth2.googleapis.com/token"
UPLOAD_URI = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
THUMB_URI = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={}"
CATEGORY_SCIENCE_TECH = "28"


def access_token():
    env = {k: os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")}
    missing = [k for k, v in env.items() if not v]
    if missing:
        sys.exit("Missing environment variables: " + ", ".join(missing) + " (see the upload setup guide in Notion)")
    body = urllib.parse.urlencode({"client_id": env["YT_CLIENT_ID"], "client_secret": env["YT_CLIENT_SECRET"],
                                   "refresh_token": env["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(TOKEN_URI, data=body)))["access_token"]


def read_kit(md):
    text = Path(md).read_text(encoding="utf-8")
    sec = lambda name: (re.search(rf"^## {name}\n(.*?)(?=^## |^# |\Z)", text, re.S | re.M) or [None, ""])[1].strip()
    tags = re.search(r"^- Tags:\s*(.+)$", text, re.M)
    title = sec("Title").splitlines()[0][:100]
    return {"title": title, "description": sec("Description")[:5000],
            "tags": [t.strip() for t in tags.group(1).split(",")] if tags else [],
            "categoryId": CATEGORY_SCIENCE_TECH, "defaultLanguage": "en", "defaultAudioLanguage": "en"}


def upload(md, video, thumb=None):
    tok = access_token()
    meta = {"snippet": read_kit(md),
            "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "embeddable": True}}
    size = os.path.getsize(video)
    start = urllib.request.Request(UPLOAD_URI, data=json.dumps(meta).encode(), method="POST", headers={
        "Authorization": "Bearer " + tok, "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    session = urllib.request.urlopen(start).headers["Location"]
    with open(video, "rb") as f:
        put = urllib.request.Request(session, data=f.read(), method="PUT", headers={
            "Authorization": "Bearer " + tok, "Content-Type": "video/mp4", "Content-Length": str(size)})
        res = json.load(urllib.request.urlopen(put, timeout=600))
    vid = res["id"]
    print("Uploaded as Private:", "https://studio.youtube.com/video/%s/edit" % vid)
    if thumb:
        with open(thumb, "rb") as f:
            req = urllib.request.Request(THUMB_URI.format(vid), data=f.read(), method="POST",
                                         headers={"Authorization": "Bearer " + tok, "Content-Type": "image/png"})
            urllib.request.urlopen(req)
        print("Thumbnail set.")
    return vid


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    upload(*sys.argv[1:4])
