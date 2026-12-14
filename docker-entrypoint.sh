#!/bin/sh
set -eu

python - <<'PY'
import os
import time

import django
from django.db import OperationalError, connections

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "recipe_api.settings")
django.setup()
connection = connections["default"]
connection.settings_dict["OPTIONS"].setdefault("connect_timeout", 3)

for attempt in range(1, 31):
    try:
        connection.ensure_connection()
    except OperationalError:
        if attempt == 30:
            raise
        if attempt == 1:
            print("Waiting for PostgreSQL...", flush=True)
        time.sleep(1)
    else:
        connection.close()
        break
PY

python manage.py migrate
python manage.py createcachetable
exec gunicorn recipe_api.wsgi:application -b :80 --workers=3 --threads=2 --keep-alive=2
