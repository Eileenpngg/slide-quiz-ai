#!/usr/bin/env bash
# Load data/quiz_answers.csv into PostgreSQL (the compose container).
# Usage, from repo root:  bash analytics/load_postgres.sh
set -euo pipefail

CSV=data/quiz_answers.csv
set -a; source .env; set +a   # export POSTGRES_USER / POSTGRES_DB from .env
PSQL=(docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB")

[[ -f $CSV ]] || { echo "Missing $CSV - run: python analytics/generate.py" >&2; exit 1; }

echo "Recreating table quiz_answer..."
"${PSQL[@]}" -c "DROP TABLE IF EXISTS quiz_answer;"
"${PSQL[@]}" < analytics/postgres_schema.sql

echo "Loading $CSV with COPY..."
# Column list = CSV header order, so the table's own column order doesn't matter.
time "${PSQL[@]}" -c "COPY quiz_answer (answer_id, quiz_attempt_id, student_id, class_id,
  concept, question_id, correct, time_taken_ms, answered_at)
  FROM STDIN WITH (FORMAT csv, HEADER true)" < "$CSV"

"${PSQL[@]}" -c "ANALYZE quiz_answer;"   # refresh planner statistics before benchmarking
"${PSQL[@]}" -c "SELECT count(*) AS rows FROM quiz_answer;"
