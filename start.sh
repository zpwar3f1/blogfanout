#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

echo "============================================================"
echo " BlogFanout - one-click demo"
echo "============================================================"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 not installed. macOS: brew install python3"
    exit 1
fi

if [ ! -d .venv ]; then
    python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate

python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt

echo "Generating mock blog posts ..."
python scripts/seed_posts.py

echo "============================================================"
echo " Running BlogFanout (3 posts x 4 channels = 12 variants)"
echo "============================================================"
python scripts/run_fanout.py

echo "============================================================"
echo " Done. Review queue in data/output/"
echo "============================================================"
