#!/usr/bin/env bash
# Load data/quiz_answers.csv into ClickHouse (the compose container).
# Usage, from repo root:  bash analytics/load_clickhouse.sh
set -euo pipefail

CSV=data/quiz_answers.csv
set -a; source .env; set +a   # export CLICKHOUSE_USER / _PASSWORD / _DB from .env
CH=(docker compose exec -T clickhouse clickhouse-client
    --user "$CLICKHOUSE_USER" --password "$CLICKHOUSE_PASSWORD" --database "$CLICKHOUSE_DB")

[[ -f $CSV ]] || { echo "Missing $CSV - run: python analytics/generate.py" >&2; exit 1; }

echo "Recreating table quiz_answer..."
"${CH[@]}" -q "DROP TABLE IF EXISTS quiz_answer"
"${CH[@]}" -q "$(cat analytics/clickhouse_schema.sql)"

echo "Loading $CSV as one batch insert..."
# CSVWithNames matches columns by the header names, not by position.
time "${CH[@]}" -q "INSERT INTO quiz_answer FORMAT CSVWithNames" < "$CSV"

"${CH[@]}" -q "SELECT count() AS rows FROM quiz_answer"
"${CH[@]}" -q "SELECT partition, count() AS parts, sum(rows) AS rows
               FROM system.parts WHERE table = 'quiz_answer' AND active
               GROUP BY partition ORDER BY partition"
