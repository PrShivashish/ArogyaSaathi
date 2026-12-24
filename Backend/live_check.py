"""Read-only availability check. --sample runs 24 GETs, three at a time."""
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
from urllib.request import urlopen
import sys


BASE = "https://prshivashish-arogyasaathi.static.hf.space"


def read(url):
    with urlopen(url, timeout=150) as response:
        if response.status != 200 or response.url != url:
            raise RuntimeError("Unexpected status or redirect")
        return response.read(), response.headers


def verify():
    html, _ = read(BASE + "/predict.html")
    assert b"connect-src 'none'" in html and b"form-action 'none'" in html
    assert b'id="heartForm"' in html and b'src="classifier.js"' in html
    assert b"window.scoreExample" in read(BASE + "/classifier.js")[0]
    assert b"scoreExample(input_list)" in read(BASE + "/script.js")[0]
    assert b"forest" in read("https://prshivashish-arogyasaathi-lab.static.hf.space/")[0].lower()
    print("Live checks passed")


def sample(i):
    start = perf_counter()
    path, marker = [("/", b"ArogyaSaathi"), ("/predict.html", b"heartForm")][i % 2]
    assert marker in read(BASE + path)[0]
    return round((perf_counter() - start) * 1000)


if __name__ == "__main__":
    verify()
    if "--sample" in sys.argv:
        with ThreadPoolExecutor(max_workers=3) as pool:
            times = sorted(pool.map(sample, range(24)))
        print("24/24 successful; ms median", (times[11]+times[12])/2,
              "p95", times[22], "max", times[-1])
