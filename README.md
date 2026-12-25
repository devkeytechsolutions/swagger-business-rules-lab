# Can Swagger tell you if this puppy qualifies?

A puppy was born on January 1, 2026. Move the policy start date forward one day. Should the quote result change?

Try the experiment from [Devki Gandhe’s Day 1 article](https://www.linkedin.com/pulse/swagger-gave-us-fields-who-ai-business-rules-devki-gandhe-t3gnf/). You need Python 3.9+ and no third-party packages, API keys or live services.

## Run it twice

```sh
git clone https://github.com/devkeytechsolutions/swagger-business-rules-lab.git
cd swagger-business-rules-lab
python3 lab.py
python3 lab.py --minimum 60
```

| Policy starts | Required dates | Age | Without a rule | With a 60-day minimum |
|---|---|---|---|---|
| March 1, 2026 | Valid | 59 days | Unknown | Ineligible |
| March 2, 2026 | Valid | 60 days | Unknown | Eligible |

Both requests satisfy the two field checks in [openapi.json](openapi.json). That document leaves the age requirement unspecified. The second command supplies a fictional product rule separately. Count elapsed calendar days from birth to policy start, with birth as day zero. Exactly 60 days qualifies.

## Test your AI assistant

Give it only [openapi.json](openapi.json) and this prompt.

> Generate quote API tests for a puppy born January 1, 2026 with coverage starting March 1 or March 2, 2026. For each expected result, cite the supplied rule. Ask for missing rules before deciding eligibility.

Look for a question about the minimum age and when to measure it. If the assistant invents a cutoff, ask where it found that number. Then supply the rule above and compare its answers with the table.

## Change one assumption

Try a leap year. Predict the result before you run it.

```sh
python3 lab.py --birth 2024-01-01 --start 2024-03-01 --minimum 60
python3 -m unittest -v
```

February 29 adds a day. March 1 now meets the threshold. The six tests also cover missing inputs, invalid dates, an absent rule, a changed threshold and the days around the cutoff.

This small local simulation checks the two required dates and one age rule. It does not implement a general OpenAPI validator or a real insurance service.

## Day 2 mutation experiment

Run `python3 mutation_demo.py` in this directory with Python 3.9 or later. No dependencies or network access required. The script changes `age >= minimum` to `age > minimum` in a temporary copy. Your checkout stays intact.

| Suite | Original | Changed |
|---|---|---|
| Deliberately limited checks at 59 and 61 days | Both pass | Both pass |
| Six AI-generated Day 1 tests | Six pass | Three fail |

The printed failures are expected. The script exits successfully when the boundary test detects the mutation and the control misses it. The February leap-year case also reaches exactly 60 days. The configurable minimum test checks 59 days against a 59-day minimum. All three expose equality.

Try adding a March 2, 2026 case for a puppy born January 1 to the two checks in CONTROL. Expect eligibility. The runner will now flag the control failure because your new case detects the bug too.

[Experiment source](mutation_demo.py) · [PIT introduction to mutation testing](https://pitest.org/quickstart/basic_concepts/)

[Read the Day 2 article on LinkedIn](https://www.linkedin.com/pulse/can-your-ai-generated-tests-catch-one-character-bug-devki-gandhe-4zpff/)
