#!/bin/sh
set -e

# Start nginx in the background
nginx -g "daemon off;" &

# Start uvicorn in the foreground
exec uvicorn cnaas_gnmi_proxy.main:app \
    --host 127.0.0.1 \
    --port 8000 \
    --workers "${UVICORN_WORKERS:-4}" \
    --log-level "${UVICORN_LOG_LEVEL:-info}"
