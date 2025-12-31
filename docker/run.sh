#!/usr/bin/env bash
set -e

python scripts/init_db.py
python backend/app.py &
streamlit run frontend/streamlit_app.py \
  --server.port="${STREAMLIT_PORT:-8501}" \
  --server.address=0.0.0.0
