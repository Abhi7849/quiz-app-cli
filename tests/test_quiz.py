import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import quiz
from quiz import Question, QuizResult


def sample_bank():
    return {
        "general": [Question("2+2?", ["3", "4"], 1, "general")],
        "tech": [Question("Bits in a byte?", ["8", "16"], 0, "tech"),
                 Question("CSS styles?", ["Pages", "Databases"], 0, "tech")],
    }


class LoadTests(unittest.TestCase):
    def test_real_questions_file_loads(self):
        bank = quiz.load_questions()
        self.assertEqual(quiz.categories(bank), ["general", "movies", "sports", "tech"])
        for questions in bank.values():
            self.assertGreaterEqual(len(questions), 5)
            for q in questions:
                self.assertTrue(0 <= q.answer < len(q.options))


class SelectTests(unittest.TestCase):
    def test_select_from_category_and_count(self):
        picked = quiz.select_questions(sample_bank(), "tech", 1, random.Random(1))
        self.assertEqual(len(picked), 1)
        self.assertEqual(picked[0].category, "tech")

    def test_select_all(self):
        picked = quiz.select_questions(sample_bank(), "all", rng=random.Random(1))
        self.assertEqual(len(picked), 3)

    def test_unknown_category_raises(self):
        with self.assertRaises(ValueError):
            quiz.select_questions(sample_bank(), "history")

    def test_bad_count_raises(self):
        with self.assertRaises(ValueError):
            quiz.select_questions(sample_bank(), "tech", 0)

    def test_shuffle_is_reproducible_with_seed(self):
        a = [q.question for q in quiz.select_questions(sample_bank(), "all", rng=random.Random(7))]
        b = [q.question for q in quiz.select_questions(sample_bank(), "all", rng=random.Random(7))]
        self.assertEqual(a, b)


class ParseChoiceTests(unittest.TestCase):
    def test_number_and_letter(self):
        self.assertEqual(quiz.parse_choice("1", 4), 0)
        self.assertEqual(quiz.parse_choice(" 4 ", 4), 3)
        self.assertEqual(quiz.parse_choice("b", 4), 1)
        self.assertEqual(quiz.parse_choice("D", 4), 3)

    def test_invalid(self):
        for bad in ["", "0", "5", "e", "hello", "1.5", "-1"]:
            self.assertIsNone(quiz.parse_choice(bad, 4), bad)


class ScoringTests(unittest.TestCase):
    def test_points_and_streak_bonus(self):
        result = QuizResult()
        self.assertEqual(quiz.apply_answer(result, True), 10)
        self.assertEqual(quiz.apply_answer(result, True), 10)
        self.assertEqual(quiz.apply_answer(result, True), 15)  # streak bonus
        self.assertEqual(result.score, 35)
        self.assertEqual(result.best_streak, 3)

    def test_wrong_answer_resets_streak(self):
        result = QuizResult()
        quiz.apply_answer(result, True)
        self.assertEqual(quiz.apply_answer(result, False), 0)
        self.assertEqual(result.current_streak, 0)
        self.assertEqual(result.accuracy, 50.0)

    def test_grade(self):
        self.assertIn("Perfect", quiz.grade(QuizResult(correct=2, total=2)))
        self.assertIn("Better luck", quiz.grade(QuizResult(correct=0, total=2)))


class RunQuizTests(unittest.TestCase):
    def play(self, answers, questions=None):
        questions = questions or [Question("2+2?", ["3", "4"], 1, "general")]
        feed = iter(answers)
        out = []
        result = quiz.run_quiz(
            questions,
            input_fn=lambda prompt="": next(feed),
            output_fn=out.append,
            rng=random.Random(0),
        )
        return result, "\n".join(out)

    def test_correct_answer_scores(self):
        # Find which shuffled position holds "4" for seed 0, then pick it.
        options, correct = quiz.shuffled_options(
            Question("2+2?", ["3", "4"], 1), random.Random(0))
        result, text = self.play([str(correct + 1)])
        self.assertEqual((result.correct, result.score), (1, 10))
        self.assertIn("Correct!", text)

    def test_invalid_input_reprompts(self):
        options, correct = quiz.shuffled_options(
            Question("2+2?", ["3", "4"], 1), random.Random(0))
        result, text = self.play(["banana", "99", str(correct + 1)])
        self.assertEqual(result.correct, 1)
        self.assertIn("Please enter a number", text)

    def test_quit_stops_early(self):
        result, text = self.play(["q"])
        self.assertEqual(result.total, 0)
        self.assertIn("stopped early", text)

    def test_shuffled_options_keeps_correct_answer(self):
        q = Question("Pick b", ["a", "b", "c"], 1)
        for seed in range(20):
            options, correct = quiz.shuffled_options(q, random.Random(seed))
            self.assertEqual(options[correct], "b")
            self.assertEqual(sorted(options), ["a", "b", "c"])


class DemoTests(unittest.TestCase):
    def test_demo_runs_without_input(self):
        out = []
        result = quiz.run_demo(quiz.load_questions(), category="tech",
                               count=3, seed=42, output_fn=out.append)
        self.assertEqual(result.total, 3)
        self.assertEqual(result.correct, 2)  # demo: correct, correct, wrong
        self.assertIn("Final score: 20", "\n".join(out))


if __name__ == "__main__":
    unittest.main()
