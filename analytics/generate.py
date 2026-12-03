"""Generate synthetic quiz_answer events as CSV. Run from repo root: python analytics/generate.py"""

import csv
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

SEED = 42  # same seed -> same data every run (reproducible benchmark)
N_CLASSES, STUDENTS_PER_CLASS = 200, 25
N_CONCEPTS, QUESTIONS_PER_CONCEPT = 20, 20
N_SITTINGS, QUESTIONS_PER_SITTING = 400_000, 10
TERM_START = datetime(2025, 1, 6)  # a Monday
TERM_WEEKS = 40
OUT = Path("data/quiz_answers.csv")


# ---------- ✍️ realism rules: you write these ----------
def concept_difficulty(rng: random.Random) -> float:
    # Spread evenly from easy (-1.5) to hard (+1.5), so some concepts are clearly harder.
    return rng.uniform(-1.5, 1.5)


def student_ability(rng: random.Random) -> float:
    # Bell curve: most students near 0 (average), ~95% between -2 and +2.
    return rng.gauss(mu=0.0, sigma=1.0)


def p_correct(ability: float, difficulty: float) -> float:
    # Logistic (S-curve): squashes any number into 0..1. Ability helps, difficulty hurts.
    # +0.5 makes an average student on an average concept right ~62% of the time.
    return 1 / (1 + math.exp(-(ability - difficulty + 0.5)))


def time_taken_ms(rng: random.Random, correct: bool, difficulty: float) -> int:
    # Log-normal: most answers near the median (~20 s), a long tail of slow ones.
    ms = rng.lognormvariate(mu=math.log(20_000), sigma=0.5)
    ms *= 1 + 0.15 * difficulty  # harder concept -> slower (factor 0.78 to 1.23)
    if not correct:
        ms *= 1.3  # wrong answers tend to take longer
    return int(min(max(ms, 2_000), 300_000))  # clamp to 2 s .. 5 min


DAY_WEIGHTS = [20, 20, 20, 20, 18, 1, 1]  # Mon..Sun: few weekend quizzes
HOUR_WEIGHTS = [0, 0, 0, 0, 0, 0, 0, 2, 10, 10, 10, 10, 10, 10, 10, 6,  # 00-15
                4, 3, 3, 5, 6, 4, 2, 1]                                 # 16-23: homework bump


def sitting_start(rng: random.Random) -> datetime:
    # Pick a week, then a weighted day and hour, then a random second within that hour.
    week = rng.randrange(TERM_WEEKS)
    day = rng.choices(range(7), weights=DAY_WEIGHTS)[0]
    hour = rng.choices(range(24), weights=HOUR_WEIGHTS)[0]
    return TERM_START + timedelta(weeks=week, days=day, hours=hour,
                                  seconds=rng.randrange(3600))
# --------------------------------------------------------


def main() -> None:
    rng = random.Random(SEED)
    difficulty = [concept_difficulty(rng) for _ in range(N_CONCEPTS)]
    ability = [student_ability(rng) for _ in range(N_CLASSES * STUDENTS_PER_CLASS)]

    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["answer_id", "quiz_attempt_id", "student_id", "class_id", "concept",
                    "question_id", "correct", "time_taken_ms", "answered_at"])
        answer_id = 0
        for attempt in range(N_SITTINGS):
            student = rng.randrange(len(ability))
            c = rng.randrange(N_CONCEPTS)  # one quiz sitting = one concept
            t = sitting_start(rng)
            for q in rng.sample(range(QUESTIONS_PER_CONCEPT), QUESTIONS_PER_SITTING):
                correct = rng.random() < p_correct(ability[student], difficulty[c])
                ms = time_taken_ms(rng, correct, difficulty[c])
                t += timedelta(milliseconds=ms)
                w.writerow([answer_id, attempt, student, student // STUDENTS_PER_CLASS,
                            f"concept_{c:02d}", c * QUESTIONS_PER_CONCEPT + q,
                            str(correct).lower(), ms, t.isoformat(sep=" ")])
                answer_id += 1


if __name__ == "__main__":
    main()
