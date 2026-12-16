---
name: log-session
description: Use at the end of every FragmentRPG working session, before a long autonomous stretch ends, and whenever the context is about to be compacted. Writes the build-log entry and rewrites docs/status.md so the next session knows where things stand.
---

# Log the session

Two files. The build log is the record and only grows. The status file is a dashboard and is rewritten.

**`docs/build-log.md`**: one entry at the bottom.

- Heading: `## <date>, <from> to <to> Central: <what, in a few words>`. Angel's clock is Eastern; Central is his
  time less one hour, and the log has always used Central.
- His words that started or steered the work, quoted, with their time, and how they were read.
- What changed, by file or part. Numbers read off their tools in this session: tests, checks, clear rates, hashes,
  boots.
- What was seen in his game and what was only booted or only tested.
- What is installed.
- What is open, and whose it is.
- A lesson, if the session taught one, in one or two lines.

**`docs/status.md`**: rewritten whole, under 120 lines.

- What is installed in his game, with its version and what it does.
- What is built and not installed, and why.
- What waits on Angel: each question once, with where it stands in the doc.
- What Claude decided without him, and where he can overrule it.
- What is next, in order.
- Only facts checked in this session or carried from the last status with their date. A wrong note here misleads
  every later session: when in doubt, leave it out and point to the log.

Then: copy any design-doc tab that changed (the `sync-design-doc` skill), commit with the session's attribution
lines, and push.
