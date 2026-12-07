"""Extra hostname features (keywords and shapes), defined BEFORE looking at any result.

Used only by notebooks/07_stacking.ipynb. The Set B features of src/features.py are unchanged.
All of them are computed from the hostname text alone (scheme, www, path and query removed).
"""
import re
from urllib.parse import urlsplit

import pandas as pd

# Fixed by hand before the experiment. Nothing is learned from the data.
KEYWORDS = ("login", "signin", "secure", "verify", "account", "update", "bank", "pay",
            "confirm", "support", "wallet", "auth", "service", "webmail", "password")
_LEET = re.compile(r"[a-z][0-9][a-z]")          # a digit between two letters, like "paypa1"
_DIGITS = re.compile(r"\d+")


def host_of(url):
    url = str(url).strip()
    if "://" not in url:
        url = "http://" + url
    host = (urlsplit(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def kw_features(host):
    runs = _DIGITS.findall(host)
    return {
        "n_keywords": sum(k in host for k in KEYWORDS),
        "has_punycode": int("xn--" in host),
        "max_digit_run": max((len(r) for r in runs), default=0),
        "n_leet": len(_LEET.findall(host)),
        "n_tokens": len([t for t in re.split(r"[.-]", host) if t]),
    }


def build_kw_table(urls):
    return pd.DataFrame([kw_features(host_of(u)) for u in urls])
