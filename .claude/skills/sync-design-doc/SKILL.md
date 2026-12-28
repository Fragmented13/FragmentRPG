---
name: sync-design-doc
description: Use when FragmentRPG's design doc on claude.ai is read or changed, a decision is recorded, Angel's answers in a tab are picked up, or a tab's copy under docs/design is refreshed. Has the doc's ids, how a tab is read into Markdown, and how a row says whose call it is.
---

# The design doc and its copies

The doc is the original; `docs/design/*.md` are copies. A rule or a number changes in the doc first.

Doc: https://claude.ai/artifact/HT4z6yHfVeFph3org1xaAr, container `{"kind":"project","id":"8536031b-54ea-493d-b25f-68ca40748117"}`.

| Tab | File id | Body node | Copy |
| --- | --- | --- | --- |
| Tab 1 (the main tab) | d6ba743a-fb03 | f6ca5364-90d1 | `docs/design/main.md` |
| The d20 draft | bd2dcdb8-4613 | bd264ae6-27be | `docs/design/d20-draft.md` |
| Rules v0 | e375c148-c48b | b96818da-5e7b | `docs/design/rules-v0.md` |
| Motion, VFX and GUI | aef24b5f-be53 | 15a56272-9d2a | `docs/design/motion-vfx-gui.md` |
| P3: the gap and the plan | f08e8d2c-5be7 | c930a54e-3315 | `docs/design/p3-plan.md` |
| Grimwilds study | 0c7ed522-8688 | 300a5b65-1892 | `docs/design/grimwilds-study.md` |
| Tools and research | 5081fd9e-c578 | e1d0d08e-57d7 | `docs/design/tools-and-research.md` |
| The review (Dec 16), placed second | 7b41f8c2-3a38 | a421a696-b515 | `docs/design/review-2026-12-16.md` |
| What to try first (Dec 17), placed third: his checklist for the first runs back | 5a8e0c32-d9f1 | d717362b-c0fd | `docs/design/what-to-try-first.md` |
| The art pass (Dec 21), placed fourth: the six looks, the numbers each is held to, the new tools, the reference library | 47448c15-cab6 | e64843e6-df6a | `docs/design/art-pass.md` |
| The base (Dec 25), placed second: the island as a base of operations, its places, prices, what is brought home | a705e8eb-04f1 | 942fc75a-9d37 | `docs/design/base.md` |
| Treasure and points (Dec 25), placed third: the chest after a fight, weapons, charms, bottles, relics; attribute points | 1f213d08-11a8 | 2135d196-5775 | `docs/design/treasure-and-points.md` |
| Cards and evolutions (Dec 21), placed fourth: every evolution, card and pair of the five classes, and the plain spells that change; written from the class files (`cards/<class>.json`, later `rules/content/`) by script | c91a96d4-d833 | 6d79e038-5372 | `docs/design/cards-and-evolutions.md` |

A tab added later gets its row here and in `docs/index.md`.

1. **Before any docs call** in a session: the docs tools' `guide` with `topic.index` (and `topic.tabs` for a new tab).
2. **Read a tab**: `read` with ref `{"object":"node","id":"<body node>"}`, the container above and payload
   `{"kind":"view"}`. A long tab is saved to a file by the tool.
3. **Copy it**: `python3 docs/tools/xml2md.py <the saved file> docs/design/<name>.md`. Read the copy to check it.
4. **Change it.** New content is a direct edit, one section a call. Rewording text that is already there goes in
   as a suggestion (the doc takes suggestions). Angel answers questions in the tab itself: read his words there.
5. **Whose call.** Angel's decisions are the "Decisions so far" table of the main tab. A row is Decided only on
   his word, quoted with its date and time. A row of Claude's is marked Proposed, or "Claude's call" with the date
   when he has said to go ahead without asking, and stays his to overrule. Never write a choice of Claude's as his.
6. **Our own names.** No name borrowed from another game goes into the doc or a file.
7. **After the change**: copy the tab again, commit the copy, and say in the build log which revision it is.

A doc's reader never saw the chat: state each fact as it stands, lead with the point, short sections, tables.
