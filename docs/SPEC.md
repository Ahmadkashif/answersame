# answersame: spec

**For:** someone who tests an AI system with short questions and known answers, and sees right answers marked wrong because they are written another way.

**Done when:**
1. Numbers, money, dates and spelling written another way count as the same.
2. A clash in a number, a "not" or an opposite word is never marked the same. Initials go to a person.
3. Every verdict is same, different or ask a person, and comes with a reason.
4. It grades a CSV or JSON lines file, and shows its count beside the exact text match.
5. `answersame demo` works offline and writes one page.
6. It is measured against people's judgments on questions not used to build it, and against the exact match, a shared word count and Google's published score.

**Out of scope:** long answers, checking facts, several correct answers at once, languages other than English.
