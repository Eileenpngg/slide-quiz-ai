CREATE TABLE quiz_answer(
    answer_id INT PRIMARY KEY,
    quiz_attempt_id INT,
    student_id INT, 
    class_id INT, 
    question_id INT,
    concept TEXT, 
    correct BOOLEAN,
    time_taken_ms INT,
    answered_at TIMESTAMP
);