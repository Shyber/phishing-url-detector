import math
import re
from collections import Counter
from urllib.parse import urlsplit

import pandas as pd
import tldextract

_extract = tldextract.TLDExtract(suffix_list_urls=(), include_psl_private_domains=True)
_IP = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def _entropy(text):
    if not text:
        return 0.0
    counts = Counter(text)
    return -sum(c / len(text) * math.log2(c / len(text)) for c in counts.values())


def _text_features(text):
    n = len(text)
    n_digits = sum(ch.isdigit() for ch in text)
    return {
        "length": n,
        "n_dots": text.count("."),
        "n_hyphens": text.count("-"),
        "n_digits": n_digits,
        "digit_ratio": n_digits / n if n else 0.0,
        "entropy": _entropy(text),
    }


def _special_char_features(text):
    return {
        "n_at": text.count("@"),
        "n_qmark": text.count("?"),
        "n_equals": text.count("="),
        "n_percent": text.count("%"),
    }


def _host_features(host):
    is_ip = bool(_IP.match(host))
    parts = _extract(host)
    subdomain = "" if is_ip else parts.subdomain
    return {
        "is_ip": int(is_ip),
        "n_subdomains": len(subdomain.split(".")) if subdomain else 0,
        "tld_len": 0 if is_ip else len(parts.suffix),
        "max_label_len": max(len(label) for label in host.split(".")),
    }


def extract_features(url, mode="host"):
    url = url.strip()
    if "://" not in url:
        url = "http://" + url
    parsed = urlsplit(url)
    host = (parsed.hostname or "").lower()
    host_no_www = host[4:] if host.startswith("www.") else host

    if mode == "host":
        return {**_text_features(host_no_www), **_host_features(host_no_www)}

    if mode == "full":
        path_parts = [p for p in parsed.path.split("/") if p]
        return {
            **_text_features(url),
            **_special_char_features(url),
            **_host_features(host_no_www),
            "host_length": len(host),
            "path_depth": len(path_parts),
            "query_length": len(parsed.query),
            "is_https": int(parsed.scheme == "https"),
            "has_www": int(host.startswith("www.")),
        }

    raise ValueError("mode must be 'host' or 'full'")


def build_feature_table(urls, mode="host"):
    return pd.DataFrame([extract_features(u, mode) for u in urls])
