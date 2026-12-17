from curl_cffi import requests
from curl_cffi.requests.exceptions import RequestException

# Alias -> latest stable Chrome profile; resolves per curl_cffi release.
# No custom headers are set here: curl_cffi's impersonate applies the matching
# browser header set (User-Agent, Accept, Accept-Language, ...). Overriding any
# of them is a bot signal that tips DataDome over its block threshold on
# lower-reputation IPs (e.g. a long-running scraper host).
IMPERSONATE = "chrome"


def get(url, *, timeout=20, **kwargs):
    kwargs.setdefault('impersonate', IMPERSONATE)
    return requests.get(url, timeout=timeout, **kwargs)
