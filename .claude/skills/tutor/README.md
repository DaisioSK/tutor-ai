# tutor — a Claude Code skill that turns lecture slides into study material

You put a course's lecture slides in a folder, and tutor turns them into:

- a concept map with prerequisites, a course outline and a 20-minute "mental model" of the course;
- a study handout that tells the whole course as one story, lecture by lecture (Markdown + phone-friendly PDF);
- explanations and quizzes on any single topic;
- feedback on notes you wrote yourself;
- past-paper analysis and a printable A4 cheat sheet for an open-book exam.

Every point cites the lecture and slide page it came from (for example `L2 p19`), so you can check it against the original.

It is for a student who has to understand a dense course quickly and only has the slides: no textbook, little time.

## Install

1. Unzip so that the folder sits at `~/.claude/skills/tutor/` (the folder must contain `SKILL.md`).
2. Install the Python packages (Python 3.8+):

   ```bash
   python3 -m pip install -r ~/.claude/skills/tutor/requirements.txt
   ```

   Nothing is installed for you. If a package is missing, the scripts fall back where they can and print the install command at the end.
3. Optional: a CJK font (for example Noto Sans CJK; `fonts-noto-cjk` on Debian/Ubuntu) if you want the Chinese PDF to render properly. The English PDF does not need it.
4. Restart Claude Code so it picks up the skill.

## Quick start

In any folder you open Claude Code in:

```
courses/
  operating-systems/        ← put the slides here (PDF, PPTX or DOCX)
    L1 Intro.pdf
    L2 Processes.pdf
```

Then run:

```
/tutor operating-systems scan         # read the slides, build the concept map (run this first)
/tutor operating-systems story        # the study handout + PDF
/tutor operating-systems cheatsheet   # printable A4 cheat sheet
```

Everything is written to `output/operating-systems/`.

## All commands

| Command | What you get |
|---|---|
| `scan` | Slide text, concept map, course outline, mental model. Run it first. |
| `story` | Study handout for the whole course, as Markdown and PDF. |
| `teach <topic>` | One concept explained: where it sits in the map, what it depends on, an example. |
| `quiz <topic>` | Practice questions on one concept. |
| `check` | A review of notes you wrote yourself. |
| `map` | The whole-course concept graph. |
| `exam-prep` | Analysis of past papers you put in the course folder, plus a core-ideas handout. |
| `cheatsheet` | A compact printable cheat sheet. |
| `assignment <N>` | Walks through code you already wrote for assignment N and why each decision was made. |
| `assignment <N> prep` | Before you start assignment N: how an expert would think it through. It does not give you a finished, submittable answer. |

You can also just ask questions about the course in plain language.

## Language

The skill was developed in Chinese; English is the default for you.

- It replies in the language you write in (English when it can't tell).
- Every file it writes comes in two versions: English, and the Chinese original it was translated from. The English copy sits next to the Chinese one with an `.en` suffix: `teach.en/`, `cheatsheet.en/`, `course-outline.en.md`, and so on. Read the `.en` files.
- A bundled script checks every English copy against the Chinese one: same sections, same slide citations, same formulas, nothing left untranslated, nothing shortened.

## What to expect

- **It is thorough, so it is slow and uses a lot of tokens.** `scan` plus `story` on a full course can take an hour or more and runs several sub-agents. A short 8-slide lecture took about 35 minutes for both.
- **It sticks to your slides.** Anything added to make an explanation work is marked as supplementary. Example numbers that are not on the slides are labelled as such.
- **Maths and images are its weak spot.** Formulas in a PDF's text layer often come out garbled, and diagrams that exist only as images are captured as screenshots. Check maths-heavy material against the slides.
- **It is a study aid, not a replacement for the slides.**

## Files in this folder

- `SKILL.md`: the instructions Claude reads (mostly in Chinese).
- `references/`: instructions for each command.
- `scripts/`: slide extraction, PDF builders and checks.
- `requirements.txt`: Python packages.

## Source and license

Source, showcase and issues: https://github.com/DaisioSK/tutor-ai

MIT License, see `LICENSE`.
