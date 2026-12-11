# Evidence to Field Brief

Turns one scientific paper into a source-grounded briefing card and quiz for field teams. Python and the OpenAI API. Built as a one day mini project in an AI consulting bootcamp.

## What it does

The app reads one paper and writes a one page briefing card for sales and field teams with no science background. Every claim has a source tag, and the card says "Not in the source" when the paper has no answer. A second script writes a 5 question quiz from the same source.

- **Source:** Verbakel et al., *Impact of point-of-care C reactive protein in ambulatory care*, BMJ Open 2019;9:e025036 (CC BY-NC 4.0, cleaned copy in `data/`)
- **Audience:** sales and field teams with no science background
- **Output:** `output/briefing_card.md` (Core messages, Likely physician questions, What the evidence does not show, Do not say) and `output/quiz.md`

## How to run

```
python3 -m pip install -r requirements.txt
cp .env.example .env      # add your OpenAI key
python3 app.py            # press Enter for the default task
python3 make_quiz.py      # optional quiz
```

## Structure

```
app.py              main flow
source_loader.py    loads and checks the source
prompt_builder.py   rules and messages
llm_client.py       model call
output_writer.py    checks sections, saves the card
make_quiz.py        quiz with JSON validation
data/  output/  evidence/
```

## Decisions

| Decision | Choice | Why |
|---|---|---|
| Direct injection or retrieval | Direct injection | The paper is about 4,000 words and fits in the context. Retrieval could drop the sentence a claim depends on. |
| Grounding | Source tag on every claim | A reviewer can check each claim against the paper. |
| Model | gpt-4o, temperature 0 | Stronger on a dense source, more repeatable. |

## Error handling

Tested on purpose, screenshots in `evidence/`: source missing, no usable text, model call fails, card missing a required section. Each stops with a clear message and saves nothing.

## What I learned

I checked every card version against the paper. v1 had no numbers, v2 compared adults and children the wrong way round, v3 and v4 mixed up pooled and guided figures, v5 is accurate and cautious. The quiz also needed two answer options corrected by hand. Validation checks the format, not the meaning.

## Limitations and next steps

- One source only, so no consensus across studies.
- Output varies between runs. A person must check every card against the paper.
- The paper is not fully consistent (Results vs Discussion on adults without guidance).
- Internal training material only. Real field messages need Medical, Legal and Regulatory review. The license is non-commercial.
- Next: a second model pass that checks claims against the source, and more sources with retrieval.

## AI use

I have used the help of AI in validating the scope, preparing code, and documentation.