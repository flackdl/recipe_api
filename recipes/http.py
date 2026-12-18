import time

from curl_cffi import requests
from curl_cffi.requests.exceptions import RequestException

# Alias -> latest stable Chrome profile; resolves per curl_cffi release.
# No custom headers are set here: curl_cffi's impersonate applies the matching
# browser header set (User-Agent, Accept, Accept-Language, ...). Overriding any
# of them is a bot signal that tips DataDome over its block threshold on
# lower-reputation IPs (e.g. a long-running scraper host).
IMPERSONATE = "chrome"

# Rotated across retry attempts so a single fingerprint isn't hammered into a
# DataDome rate-limit.
IMPERSONATE_TARGETS = ("chrome", "firefox", "safari")

# Statuses worth retrying (DataDome blocks + transient server errors).
RETRY_STATUSES = {403, 500, 502, 503, 504}


def get(url, *, timeout=20, retries=3, impersonate=None, **kwargs):
    last_exc = None
    for attempt in range(retries):
        target = impersonate or IMPERSONATE_TARGETS[attempt % len(IMPERSONATE_TARGETS)]
        try:
            response = requests.get(url, timeout=timeout, impersonate=target, **kwargs)
        except Exception as e:
            last_exc = e
        else:
            if response.status_code in RETRY_STATUSES:
                last_exc = RequestException(
                    'retryable status {} for {}'.format(response.status_code, url))
            else:
                response.raise_for_status()
                return response
        if attempt + 1 < retries:
            time.sleep(2 ** attempt)  # 1s, 2s, 4s backoff
    raise last_exc
