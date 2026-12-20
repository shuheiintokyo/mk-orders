"""One-time YouTube sign-in for the MKProductionLab Uploader (run this on your own Mac).

    python3 ~/Downloads/yt_signin.py ~/Downloads/client_secret_*.json

It opens your browser. Choose the MK Production account (mkproductionlab@gmail.com) and allow
"Manage your YouTube videos" (upload). Your password goes only to Google; this script never sees it.
When it's done it prints three lines. Copy them into the cloud environment's environment variables
(Project settings > Cloud environment > gear > Environment variables). Don't paste them into a chat.
Uses only Python's standard library, nothing to install.
"""
import base64, hashlib, http.server, json, os, secrets, sys, urllib.parse, urllib.request, webbrowser

SCOPE = "https://www.googleapis.com/auth/youtube.upload"

def main(path):
    c = json.load(open(os.path.expanduser(path)))["installed"]
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(16)
    got = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            got.update({k: v[0] for k, v in q.items()})
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write("<h2>Done. You can close this tab and go back to the Terminal.</h2>".encode())
        def log_message(self, *a): pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    redirect = f"http://127.0.0.1:{srv.server_address[1]}"
    url = c["auth_uri"] + "?" + urllib.parse.urlencode({
        "client_id": c["client_id"], "redirect_uri": redirect, "response_type": "code", "scope": SCOPE,
        "access_type": "offline", "prompt": "consent", "state": state,
        "code_challenge": challenge, "code_challenge_method": "S256"})
    print("Opening your browser. If it doesn't open, copy this link into Edge:\n\n" + url + "\n")
    webbrowser.open(url)
    while "code" not in got and "error" not in got:
        srv.handle_request()
    if "error" in got or got.get("state") != state:
        sys.exit("Sign-in was cancelled or failed: " + got.get("error", "state mismatch"))
    body = urllib.parse.urlencode({"code": got["code"], "client_id": c["client_id"], "client_secret": c["client_secret"],
                                   "redirect_uri": redirect, "grant_type": "authorization_code", "code_verifier": verifier}).encode()
    tok = json.load(urllib.request.urlopen(urllib.request.Request(c["token_uri"], data=body)))
    if "refresh_token" not in tok:
        sys.exit("Google returned no refresh token. Remove the app's access at myaccount.google.com/permissions and run again.")
    print("Signed in. Add these three environment variables to the cloud environment, then delete the JSON file from Downloads:\n")
    print("YT_CLIENT_ID=" + c["client_id"])
    print("YT_CLIENT_SECRET=" + c["client_secret"])
    print("YT_REFRESH_TOKEN=" + tok["refresh_token"])

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else sys.exit("usage: python3 yt_signin.py <client_secret JSON>"))
