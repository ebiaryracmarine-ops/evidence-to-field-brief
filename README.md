# Mini NotebookLM: Field Briefing Card for Point-of-Care CRP Testing

A Python app that reads one source, sends it to an LLM and writes a source-grounded briefing card for field teams. If the source does not contain the information, the card says "not in the source".

## Purpose and audience
The card helps sales and field teams (no science background) prepare for conversations with physicians without overstating the evidence. It has core messages, likely physician questions, what the evidence does not show, and a "do not say" list. This is internal training material. Real field messages need Medical, Legal and Regulatory review.

## Source
Verbakel JY et al., "Impact of point-of-care C reactive protein in ambulatory care: a systematic review and meta-analysis", BMJ Open 2019;9:e025036, DOI 10.1136/bmjopen-2018-025036. License CC BY-NC 4.0, used for a non-commercial course project. File: `data/verbakel_2019_poc_crp_review.md` (abstract to conclusions, references removed).

## Decisions
| Decision | Answer |
|---|---|
| Source | Verbakel et al. 2019, systematic review of point-of-care CRP testing |
| Task | Create a field briefing card for physician conversations |
| Audience | Sales and field teams |
| Artifact and format | Briefing card, markdown |
| LLM and model | OpenAI, gpt-4o-mini |
| Context method | Direct injection |
| Why it fits | The source is about 4,000 to 5,000 words, so it fits in one prompt. Retrieval would add complexity with no benefit for one short document. |
| Limitation | One paper only, so no comparison with other studies |

## Setup
Python 3.10 or newer and an OpenAI API key.
```bash
python3 -m pip install -r requirements.txt
cp .env.example .env
```
Add your key to `.env`. Never commit `.env`.

Packages: `openai`, `python-dotenv`.
Environment variable: `OPENAI_API_KEY`.

## Run
```bash
python3 app.py
```
Press Enter for the default task, or type your own.

## Output
The card is saved to `output/briefing_card.md`. One generated card is included as evidence.

## Error handling
The app shows a clear message if the source file is missing, the source has no usable text, the LLM call fails, or the output is missing a required section.

## Limitation and next improvement
Limitation: one source only, and the model may simplify too much. Next improvement: a quiz for the field team as a second output format.