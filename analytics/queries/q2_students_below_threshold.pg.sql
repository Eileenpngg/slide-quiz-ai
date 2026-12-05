SELECT student_id,
       round(100.0 * avg(correct::int), 1) AS accuracy_pct,
       count(*) AS answers
FROM quiz_answer
WHERE class_id = 3
GROUP BY student_id
HAVING avg(correct::int) < 0.5
ORDER BY accuracy_pct, student_id;
