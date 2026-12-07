import os
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

headers = {
    "Host": os.environ["DJANGO_ALLOWED_HOSTS"].split(",")[0].strip(),
    "X-Forwarded-Proto": "https",
}
base = "http://127.0.0.1:8000"
checks = [("/health/", 200)]
if "--health-only" not in sys.argv:
    checks += [("/api/schema/", 200), ("/api/docs/", 200), ("/api/v1/professionals/", 401)]

for path, expected in checks:
    try:
        with urlopen(Request(base + path, headers=headers), timeout=5) as response:
            status = response.status
    except HTTPError as error:
        status = error.code
    if status != expected:
        raise SystemExit(f"{path}: HTTP {status}, expected {expected}")
    print(f"{path}: HTTP {status}")
