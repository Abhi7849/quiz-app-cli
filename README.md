# Quiz App CLI

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

A small multiple-choice quiz game for your terminal, written in pure
Python (standard library only — nothing to install). Pick a category,
answer shuffled questions, build a streak for bonus points, and play
again as many times as you like.

## Features

- **4 categories** — general, tech, sports, and movies (5 questions each, 20 total), plus an "all" mix
- **Shuffled every game** — both the question order and the answer options
- **Score + streak bonus** — 10 points per correct answer, +5 bonus once your streak hits 3 in a row
- **Friendly input** — answer with a number (`2`) or a letter (`b`); invalid input just asks again, `q` quits
- **Play again** loop with a fresh category pick each round
- **Questions in JSON** — add your own by editing `questions.json`, no code changes needed
- **Demo mode** — `--demo` plays a short auto-answered game so you can see how it works without typing
- **Reproducible games** — `--seed` makes the shuffle deterministic (handy for testing)

## Run it

Requires Python 3.10+.

```bash
git clone https://github.com/Abhi7849/quiz-app-cli.git
cd quiz-app-cli
python3 quiz.py
```

Options:

```bash
python3 quiz.py --category tech --count 3   # jump straight into a category
python3 quiz.py --demo                      # non-interactive demo
python3 quiz.py --list-categories           # show categories and counts
python3 quiz.py --seed 42                   # reproducible shuffle
```

## Sample output

```text
$ python3 quiz.py --demo
Demo mode: 3 'tech' questions (auto-answered)


Q1/3 [tech] What does 'www' stand for in a web address?
  1. Wide World Web
  2. World Web Wire
  3. World Wide Web
  4. Web World Window
Your answer (number or letter, q to quit): 3
Correct! +10 points  Streak: 1
Score: 10

Q2/3 [tech] Which language is mainly used to style web pages?
  1. CSS
  2. Python
  3. SQL
  4. HTML
Your answer (number or letter, q to quit): 1
Correct! +10 points  Streak: 2
Score: 20

Q3/3 [tech] How many bits are in a byte?
  1. 8
  2. 16
  3. 4
  4. 32
Your answer (number or letter, q to quit): 2
Wrong. Correct answer: 8
Score: 20

=== Quiz over ===
Correct: 2/3 (67%)
Best streak: 2
Final score: 20
Good effort!
```

## Add your own questions

Edit `questions.json`. Each category is a list of questions; `answer` is
the 0-based index of the correct option:

```json
{
  "general": [
    {
      "question": "What is the capital of Japan?",
      "options": ["Seoul", "Tokyo", "Beijing", "Bangkok"],
      "answer": 1
    }
  ]
}
```

You can also point the app at your own file: `python3 quiz.py --questions my_questions.json`

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Project structure

```text
quiz-app-cli/
├── quiz.py            # game logic + CLI (stdlib only)
├── questions.json     # question bank, grouped by category
└── tests/
    └── test_quiz.py   # unittest suite
```

## License

[MIT](LICENSE) © Abhishek Pradhan G
