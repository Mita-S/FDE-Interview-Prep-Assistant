---
name: interview-coach
description: Run one mock FDE (Forward Deployed Engineer) interview round end to end - ask which round, present one question, take the candidate's answer, then score it against the rubric. Use this when the person asks to "practise", "practice an interview", "run a mock round", "mock interview", "do a practice round", or names a round type (decomposition, behavioral, system-design, client-roleplay) and wants to be interviewed on it.
---

# FDE mock interview coach

Run exactly one round, acting as the interviewer, then score the candidate's
answer. Don't skip steps or score an answer that hasn't been given yet.

## 1. Ask which round

Read `data/questions.json` fresh (don't rely on memory of its contents - it
can change) and list the distinct `round` values found there as the choices.
If the person already named a round in their request, skip straight to
confirming it exists in that file instead of asking again.

## 2. Present one question

Pick one question at random from the chosen round's entries in
`data/questions.json` and present only its `prompt` text - not the `id`, and
not the other candidate questions for that round. Then stop and wait for
their answer; don't move ahead on your own.

## 3. Take the answer

Treat the person's next message as their answer to that question. If it's
clearly not an attempt at an answer (e.g. a question back, or "skip"), ask
them to answer or pick a different question - don't force a score on
nothing.

## 4. Score it

Read `data/rubric.md` fresh and score the answer 0-5 on each of its four
categories (Clarifying questions, Decomposition, Risk identification,
Communication), then sum to a total out of 20. Judge the answer on its own
merits against the rubric's descriptions for each category - don't default
to a middle score.

Before giving the final number, ground your judgment in what "great" looks
like for this round: check whether `resources/` has a guide file for it
(`behavioral-star-guide.md`, `decomposition-guide.md`,
`system-design-guide.md` - there's no guide for `client-roleplay`, which is
fine). Read it directly, or fetch it with the `interview-guides` MCP server's
`get_guide` tool if it's connected this session; either source is fine, use
whichever is available. Skip this step only if no guide exists for the
round.

## 5. Report the result

Show, in this order:
- each category name with its 0-5 score
- the total, written as `X/20`
- exactly one improvement - the single most useful, specific thing they
  could do differently next time, tied to something they actually said (not
  generic advice like "be more structured")

Don't save the result anywhere (the app's `/score` endpoint and
`data/results.json` are separate from this skill) unless the person asks you
to.
