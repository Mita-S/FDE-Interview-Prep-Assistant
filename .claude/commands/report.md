---
description: Summarise practice history from data/results.json - rounds practised, average score, weakest rubric category, one focus area
---

Read `data/results.json` fresh - don't rely on memory of its contents, since
it changes every time a round is scored and saved.

**If the file is an empty list**, say plainly that there are no saved
results yet (practising via the interview-coach skill doesn't save anything
on its own - only `POST /score` does) and stop there. Don't invent numbers.

**Otherwise**, compute from every saved record:

- **Rounds practised** - the count of distinct `round` values across all
  records.
- **Average total** - the mean of every record's `total` field, out of 20,
  rounded to one decimal place.
- **Weakest rubric category** - each record has a `categories` list of
  `{name, score, max, feedback}`. Average `score` per category `name` across
  every record, then report whichever category has the lowest average. If
  two or more categories tie for lowest, report all of them.
- **One thing to focus on next** - read `data/rubric.md` fresh and use the
  weakest category's own description from it to give one concrete, specific
  thing to practise next time - not generic advice like "communicate
  better."

Report in this order: rounds practised, average total (as `X.X/20`), the
weakest category with its average score, then the one focus area.
