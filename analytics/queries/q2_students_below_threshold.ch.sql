SELECT student_id,
       round(100 * avg(correct), 1) AS accuracy_pct,
       count(*) AS answers
FROM quiz_answer
WHERE class_id = 3
GROUP BY student_id
HAVING accuracy_pct < 50
ORDER BY accuracy_pct, student_id;
