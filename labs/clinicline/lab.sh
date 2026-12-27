#!/bin/sh
set -e
cd "$(dirname "$0")"
if [ ! -f .venv/.ready ]; then
  echo "Preparing the lab for first use..."
  [ -x .venv/bin/python ] || python3 -m venv .venv || { echo "Python 3.11 or newer with venv support is required."; exit 1; }
  .venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt
  touch .venv/.ready
fi
[ $# -gt 0 ] || set -- start
exec .venv/bin/python manage.py "$@"
