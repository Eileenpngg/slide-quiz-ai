SELECT toDate(answered_at) AS day,
       count(*) AS answers
FROM quiz_answer
WHERE class_id = 3
  AND answered_at >= '2025-03-03'
  AND answered_at <  '2025-03-10'
GROUP BY day
ORDER BY day;
