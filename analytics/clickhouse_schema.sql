CREATE TABLE quiz_answer
(
    answer_id        UInt64,                 -- grows fastest (one per answer), so widest type
    quiz_attempt_id  UInt32,
    student_id       UInt32,                 -- 5,000 now; UInt32 leaves room to grow
    class_id         UInt16,                 -- 200 classes
    concept          LowCardinality(String), -- 20 values; dictionary-encoded, new concepts need no ALTER
    question_id      UInt16,                 -- 400 questions
    correct          Bool,
    time_taken_ms    UInt32,                 -- up to 300,000; UInt16 (max 65,535) would overflow
    answered_at      DateTime64(3)           -- keeps the milliseconds in the CSV
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(answered_at)           -- ~10 monthly partitions; not per student (5,000 tiny parts)
ORDER BY (class_id, concept, answered_at);   -- teacher queries filter by class first, then concept
