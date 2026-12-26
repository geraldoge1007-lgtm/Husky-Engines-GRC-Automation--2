"""Read-only normalized evidence API adapter. No network in default lab."""
import json
import os
import urllib.request
from urllib.parse import urlsplit

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def fetch_snapshot(url, approved_host, token_env="GRC_EVIDENCE_TOKEN", *, opener=None):
    p=urlsplit(url)
    if p.scheme!="https" or p.hostname!=approved_host or p.username or p.password or p.port not in (None,443) or p.fragment or p.query:
        raise ValueError("Endpoint not in approved HTTPS origin; use fixed path")
    token=os.environ.get(token_env)
    if not token: raise ValueError("Missing short-lived read-only token")
    # Fixed endpoint must supply complete normalized record with externally reconciled inventory.
    request=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/json"},method="GET")
    opener=opener or urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    try:
        with opener.open(request,timeout=20) as response:
            if response.status!=200 or response.headers.get_content_type()!="application/json": raise ValueError("Unexpected response")
            raw=response.read(2_000_001)
            if len(raw)>2_000_000: raise ValueError("Response exceeds limit")
        return json.loads(raw)
    except (OSError,ValueError) as exc:
        raise RuntimeError("Evidence acquisition failed: "+type(exc).__name__) from None
