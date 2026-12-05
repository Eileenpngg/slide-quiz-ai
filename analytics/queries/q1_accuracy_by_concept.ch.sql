SELECT concept,
       round(100 * avg(correct), 1) AS accuracy_pct,
       count(*) AS answers
FROM quiz_answer
WHERE class_id = 3
GROUP BY concept
ORDER BY accuracy_pct, concept;
