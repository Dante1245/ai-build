#!/usr/bin/env bash
set -euo pipefail
(cd frontend && npm run build)
python -m compileall backend/app
