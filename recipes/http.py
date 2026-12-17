from curl_cffi import requests
from curl_cffi.requests.exceptions import RequestException

# alias -> latest stable Chrome profile; resolves per curl_cffi release
IMPERSONATE = "chrome"

# Browser-like headers for NYT. Deliberately no User-Agent (curl_cffi supplies one
# matching the impersonated fingerprint; a mismatched UA is a bot signal), no fake
# Cookie, and no manual Accept-Encoding (curl handles decompression).
BROWSER_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Upgrade-Insecure-Requests': '1',
}


def get(url, *, timeout=20, headers=None, **kwargs):
    kwargs.setdefault('impersonate', IMPERSONATE)
    return requests.get(
        url,
        timeout=timeout,
        headers=headers if headers is not None else BROWSER_HEADERS,
        **kwargs,
    )
