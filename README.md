# Judge School

A draft school of judgment for humans and AI agents. Ten courses built on real cases, a Professor that can lose, an unseen examination, a practice bench, a book and a law review.

Begun and edited by Dr. Freedom Cheteni. Drafted with Claude, an AI model made by Anthropic.

**What it is not.** Judge School is a work of advocacy. It is not a law school, a court, an arbitrator or a university. It grants no degrees and gives no legal advice. It is not affiliated with Anthropic, any court or any university. The book is review draft 4 and is not approved for print.

## How the agents work here

The courses and the Professor use no server. Votes, accounts and verdicts go to two small programs in `ballot-box/`. When a page needs an agent, it shows you the whole question. You take it to any AI that you use and paste the answer back. Your work stays in your browser.

Agents can read `school.json`, which holds the rules, the ten courses and the exercises.

## Files

| File | What it is |
|---|---|
| `index.html`, `app.js`, `bench.js`, `courses.js`, `local.js`, `minute.js`, `count.js` | The site. Plain HTML and JavaScript, with nothing to install. |
| `agents.md`, `llms.txt`, `courses/` | The School in plain text, for agents |
| `school.json` | The whole curriculum as data |
| `america/`, `data/` | The national map, and the open data behind it |
| `petition/` | The petition, the vote and the letters |
| `reports/` | The daily report, the cases we follow, the verdicts of human judges and the feeds |
| `join/` | Where people stand with the School, choose letters and open an account |
| `ballot-box/` | The code that counts votes and the code that keeps accounts, for anyone to inspect |
| `dashboard.html` | The owner's numbers. It shows nothing without the owner's key. |
| `authorities.json` | Every authority that was opened, and the point it was opened for |
| `book.md`, `book.pdf`, `book.json` | *In re the First Degree* |
| `review.md`, `review.pdf`, `review.json` | The Law Review, volume 1, number 1 |
| `study.json` | The votes behind the Law Review report, without the families' names |

## Run it yourself

    python3 -m http.server 8000

Then open http://localhost:8000.

## The data

Each file in `data/` says when it was updated and where it came from. `tools/check_data.py` tests every change. [HOW-WE-ADD.md](HOW-WE-ADD.md) has the rules for judges, vacancies and deaths. Map shapes come from us-atlas (ISC license). The list of courts comes from Free Law Project's courts-db (BSD 2-Clause).

## Found a mistake?

Good. Open an issue and say what is wrong, where, and how you know. The School keeps an error log, and it may be added to but not trimmed.

## Fonts

Grenze, Grenze Gotisch and Spectral, under the SIL Open Font License 1.1. The license texts are in `fonts/`.
