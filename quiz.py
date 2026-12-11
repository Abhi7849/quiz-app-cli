#!/usr/bin/env python3
"""Quiz App CLI - a small multiple-choice quiz in your terminal.

Pure Python standard library. Questions live in questions.json next to
this file, so adding your own is just editing JSON.

Scoring:
    * Correct answer: 10 points
    * Streak bonus:   +5 extra points for each correct answer once your
                      streak reaches 3 in a row
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from dataclasses import dataclass, field
from pathlib import Path

BASE_POINTS = 10
STREAK_BONUS = 5
STREAK_THRESHOLD = 3
DEFAULT_QUESTIONS_FILE = Path(__file__).with_name("questions.json")


@dataclass
class Question:
    question: str
    options: list[str]
    answer: int  # index into options
    category: str = "general"

    @classmethod
    def from_dict(cls, data: dict, category: str = "general") -> "Question":
        return cls(
            question=str(data["question"]),
            options=[str(o) for o in data["options"]],
            answer=int(data["answer"]),
            category=str(data.get("category", category)),
        )


@dataclass
class QuizResult:
    score: int = 0
    correct: int = 0
    total: int = 0
    best_streak: int = 0
    current_streak: int = 0

    @property
    def accuracy(self) -> float:
        return (self.correct / self.total * 100) if self.total else 0.0


def load_questions(path: Path | str = DEFAULT_QUESTIONS_FILE) -> dict[str, list[Question]]:
    """Load questions.json -> {category: [Question, ...]}.

    Expected JSON shape:
        {"general": [{"question": "...", "options": [...], "answer": 0}], ...}
    """
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    if not isinstance(raw, dict) or not raw:
        raise ValueError("questions file must be a non-empty object of categories")
    bank: dict[str, list[Question]] = {}
    for category, items in raw.items():
        questions = [Question.from_dict(item, category) for item in items]
        for q in questions:
            if len(q.options) < 2:
                raise ValueError(f"Question needs at least 2 options: {q.question!r}")
            if not 0 <= q.answer < len(q.options):
                raise ValueError(f"Answer index out of range: {q.question!r}")
        bank[str(category).lower()] = questions
    return bank


def categories(bank: dict[str, list[Question]]) -> list[str]:
    return sorted(bank)


def select_questions(
    bank: dict[str, list[Question]],
    category: str = "all",
    count: int | None = None,
    rng: random.Random | None = None,
) -> list[Question]:
    """Pick shuffled questions from one category (or all), capped at count."""
    rng = rng or random.Random()
    category = category.lower()
    if category == "all":
        pool = [q for items in bank.values() for q in items]
    elif category in bank:
        pool = list(bank[category])
    else:
        raise ValueError(
            f"Unknown category {category!r}. Choose from: all, {', '.join(categories(bank))}"
        )
    rng.shuffle(pool)
    if count is not None:
        if count < 1:
            raise ValueError("count must be at least 1")
        pool = pool[:count]
    return pool


def shuffled_options(question: Question, rng: random.Random) -> tuple[list[str], int]:
    """Return (options in shuffled order, index of the correct one)."""
    order = list(range(len(question.options)))
    rng.shuffle(order)
    options = [question.options[i] for i in order]
    return options, order.index(question.answer)


def parse_choice(text: str, num_options: int) -> int | None:
    """Parse '1'..'N' or 'a'.. into a 0-based index. None if invalid."""
    text = text.strip().lower()
    if not text:
        return None
    if text.isdigit():
        value = int(text) - 1
    elif len(text) == 1 and "a" <= text <= "z":
        value = ord(text) - ord("a")
    else:
        return None
    return value if 0 <= value < num_options else None


def apply_answer(result: QuizResult, is_correct: bool) -> int:
    """Update result for one answer; return points earned."""
    result.total += 1
    if not is_correct:
        result.current_streak = 0
        return 0
    result.correct += 1
    result.current_streak += 1
    result.best_streak = max(result.best_streak, result.current_streak)
    points = BASE_POINTS
    if result.current_streak >= STREAK_THRESHOLD:
        points += STREAK_BONUS
    result.score += points
    return points


def grade(result: QuizResult) -> str:
    pct = result.accuracy
    if pct == 100:
        return "Perfect score! Quiz master!"
    if pct >= 80:
        return "Great job!"
    if pct >= 60:
        return "Good effort!"
    if pct >= 40:
        return "Not bad - keep practising!"
    return "Better luck next time!"


def run_quiz(questions, input_fn=input, output_fn=print, rng=None) -> QuizResult:
    """Play one round. input_fn/output_fn are injectable for testing."""
    rng = rng or random.Random()
    result = QuizResult()
    for number, question in enumerate(questions, start=1):
        options, correct_index = shuffled_options(question, rng)
        output_fn(f"\nQ{number}/{len(questions)} [{question.category}] {question.question}")
        for i, option in enumerate(options):
            output_fn(f"  {i + 1}. {option}")
        while True:
            try:
                raw = input_fn("Your answer (number or letter, q to quit): ")
            except EOFError:
                raw = "q"
            if raw.strip().lower() in {"q", "quit", "exit"}:
                output_fn("Quiz stopped early.")
                return result
            choice = parse_choice(raw, len(options))
            if choice is not None:
                break
            output_fn(f"Please enter a number from 1 to {len(options)} (or q to quit).")
        points = apply_answer(result, choice == correct_index)
        if choice == correct_index:
            bonus = " (streak bonus!)" if points > BASE_POINTS else ""
            output_fn(f"Correct! +{points} points{bonus}  Streak: {result.current_streak}")
        else:
            output_fn(f"Wrong. Correct answer: {options[correct_index]}")
        output_fn(f"Score: {result.score}")
    return result


def show_summary(result: QuizResult, output_fn=print) -> None:
    output_fn("\n=== Quiz over ===")
    output_fn(f"Correct: {result.correct}/{result.total} ({result.accuracy:.0f}%)")
    output_fn(f"Best streak: {result.best_streak}")
    output_fn(f"Final score: {result.score}")
    output_fn(grade(result))


def ask_category(bank, input_fn=input, output_fn=print) -> str:
    names = categories(bank)
    output_fn("Categories:")
    for i, name in enumerate(names, start=1):
        output_fn(f"  {i}. {name} ({len(bank[name])} questions)")
    output_fn(f"  {len(names) + 1}. all")
    while True:
        try:
            raw = input_fn("Pick a category (number or name): ").strip().lower()
        except EOFError:
            return "all"
        if raw in bank or raw == "all":
            return raw
        choice = parse_choice(raw, len(names) + 1)
        if choice is not None:
            return names[choice] if choice < len(names) else "all"
        output_fn(f"Please enter 1-{len(names) + 1} or a category name.")


def ask_yes_no(prompt: str, input_fn=input, output_fn=print) -> bool:
    while True:
        try:
            raw = input_fn(prompt).strip().lower()
        except EOFError:
            return False
        if raw in {"y", "yes"}:
            return True
        if raw in {"n", "no", ""}:
            return False
        output_fn("Please answer y or n.")


def run_demo(bank, category: str = "tech", count: int = 3, seed: int = 42,
             output_fn=print) -> QuizResult:
    """Non-interactive demo: auto-answers so anyone can see how it plays."""
    rng = random.Random(seed)
    questions = select_questions(bank, category, count, rng)
    output_fn(f"Demo mode: {len(questions)} '{category}' questions (auto-answered)\n")
    # Answer correctly, correctly, then wrong on purpose to show both paths.
    script = iter(["__correct__", "__correct__", "__wrong__"] * len(questions))
    state: dict = {}

    def demo_input(prompt: str = "") -> str:
        # Peek at the current question's shuffled options via closure state
        # set by the wrapper below; fall back to option 1.
        mode = next(script, "__correct__")
        correct = state.get("correct_index", 0)
        num = state.get("num_options", 4)
        pick = correct if mode == "__correct__" else (correct + 1) % num
        output_fn(f"{prompt}{pick + 1}")
        return str(pick + 1)

    # Wrap shuffled_options so the demo knows the right answer to simulate.
    original = shuffled_options

    def tracking_shuffle(question, r):
        options, correct_index = original(question, r)
        state["correct_index"] = correct_index
        state["num_options"] = len(options)
        return options, correct_index

    globals()["shuffled_options"] = tracking_shuffle
    try:
        result = run_quiz(questions, input_fn=demo_input, output_fn=output_fn, rng=rng)
    finally:
        globals()["shuffled_options"] = original
    show_summary(result, output_fn)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="A small CLI quiz game.")
    parser.add_argument("--category", help="general, tech, sports, movies, or all")
    parser.add_argument("--count", type=int, help="number of questions (default: all in category, max 10)")
    parser.add_argument("--seed", type=int, help="random seed, for reproducible shuffles")
    parser.add_argument("--demo", action="store_true",
                        help="non-interactive demo run (no typing needed)")
    parser.add_argument("--list-categories", action="store_true",
                        help="list categories and exit")
    parser.add_argument("--questions", default=str(DEFAULT_QUESTIONS_FILE),
                        help="path to a questions JSON file")
    args = parser.parse_args(argv)

    try:
        bank = load_questions(args.questions)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"Could not load questions: {exc}", file=sys.stderr)
        return 1

    if args.list_categories:
        for name in categories(bank):
            print(f"{name}: {len(bank[name])} questions")
        return 0

    if args.demo:
        try:
            run_demo(bank, category=(args.category or "tech"),
                     count=args.count or 3, seed=args.seed if args.seed is not None else 42)
        except ValueError as exc:
            print(exc, file=sys.stderr)
            return 1
        return 0

    rng = random.Random(args.seed)
    print("Welcome to Quiz App CLI!")
    print(f"Correct = {BASE_POINTS} pts, streak of {STREAK_THRESHOLD}+ = +{STREAK_BONUS} bonus pts.")
    while True:
        category = args.category.lower() if args.category else ask_category(bank)
        count = args.count if args.count else 10
        try:
            questions = select_questions(bank, category, count, rng)
        except ValueError as exc:
            print(exc, file=sys.stderr)
            return 1
        result = run_quiz(questions, rng=rng)
        show_summary(result)
        if not ask_yes_no("\nPlay again? (y/n): "):
            print("Thanks for playing!")
            return 0
        args.category = None  # let the player pick again next round


if __name__ == "__main__":
    raise SystemExit(main())
