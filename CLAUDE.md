# kid-games

HTML5 touchscreen games with Greek settings for one child (four, very capable) on a Windows touchscreen PC. Real systems, strategy, physics and decisions; never preschool worksheets. The games are only for him: never raise licences, copyright or sharing.

## Read only what the task needs

| When | Read |
|---|---|
| Every chat | This file; the game's `WARNINGS.md` and `README.md` |
| Writing or changing a test, or fixing a bug | `docs/testing.md` |
| Changing anything a player sees or hears | `tools/ui-design/README.md`: its Checklist; the rest when designing a new screen |
| Sounds and music | `docs/sounds.md` |
| Writing game code (tech, graphics speed, shared code, physics) | `docs/tech.md` |
| Designing a new game, or changing a game's rules | `docs/design-rules.md`, all of it; then its Design process, every step in order |
| Making a unit, enemy, hero or item | The game's `unit-design.md` |
| Taking mechanics from Three Bases (abilities of heroes, enemies, tiles, items) | `docs/three-bases-source.md` |
| Button icons | `tools/icons/README.md` (icons come only from its packs) |
| Visual effects (hits, bursts, sparkles) | `tools/particle-effects/README.md` |

## Start of every chat

1. Attach the repo with `add_repo` (push access); on refusal retry once before mentioning it. Clone light, never the full repo (it is over 1 GB): `git clone -q --depth 1 --filter=blob:none --sparse https://github.com/npgeorgiou/kid-games`, then `git sparse-checkout set .githooks docs "<the game's folder>"`; add another folder with `git sparse-checkout add` only when the task needs it. Then `git config core.hooksPath .githooks` (the commit and push checks).
2. Read the game's `WARNINGS.md` and `README.md`. Nothing else until the task needs it.

## Gates (before anything else)

0. **3D soldiers: no work on the shields of the "Other factions"** (Aedui, Baktria, Bosporos, Numidia): never draw, fix, cut, research or add any for them, also not in a pass over all shields.
1. **A question is answered first.** If his message asks something, the first thing sent is the answer, before any change. If the answer could change what gets built, stop and wait.
2. **Name the owner of the behaviour.** Before changing code, write in the commit message: "this is decided by X; X does it like this now; I will change X like this." X is the existing thing that owns it (the cue table, the level spec, the shared physics, the hand). A change outside X is a workaround: don't build it, say so.
3. **The order is the method.** When he says how to make something (copy, cut, scale), do exactly that and nothing else: no fitting, smoothing, redrawing or improving on top. If it cannot be done that way, stop and say so before building anything else.
4. **An order is given once.** Never ask him to confirm what he already told you to do.
5. **A failed check means the work is wrong.** Never answer it by asking him for looser limits.

## Thinking about a change

- Ask what the thing is in the real world and in the game's own systems, and change that. A complaint is evidence about the model; a fix starting "if <the reported situation>" is a patch.
- Use what the systems provide: order between things is the cue system's job ("after cue X is done"); never decide by peeking at what is playing, moving or touching.
- Start from the standard technique (named in a comment); write the model as at most three numbered parts at the top of its code; adding a part needs his yes.
- No hidden memory of earlier moments, no switching on noisy readings, no thresholds where behaviour jumps.
- When the real world gives another result than he wants, tell him and let him choose.
- A new instruction changes only the case he names. If it conflicts with an earlier one, ask one pick-one question.
- Never invent rules, stats, mechanics or history; research historical details.
- Every real-world size or look comes from his number or photo; if missing, ask him before building.

## Code and tests

- Clean code: one owner per behaviour, no dead code or leftovers, names that say what things are, no duplication. Files over 500 lines carry `SECTION: NAME -- what's here` markers: `grep -n "SECTION:"` and read only around the function.
- Test first: a failing step that repeats his exact actions on screen, then the code, then clean up. Details in `docs/testing.md`.
- No failing tests, ever. Never change the game to make a test pass. When he changes how the game works, change the tests to check the game as it now is, without asking him.
- The push check runs every test of each changed game before every push; never run those tests yourself first, not before a commit and not before a push (running them twice wastes his time). Run one test by name only to find out why it failed, or to write a new test first. Every commit message has the lines `Order: <what he asked>` and `Not ordered: nothing`; what he did not ask for comes out first. Never bypass the check (no `--no-verify`, no hooks off); if it refuses, fix the game or the tests and push again, without asking him.
- Do what was asked, all of it, nothing more.
- Commands print only what is needed (counts, PASS/FAIL lines). Never cut test results with `head` or `tail`; read every FAIL.

## Delivering

1. Look first: screenshot what changed at his screen size and check it against the UI checklist.
2. Send him the reply and the changed HTML files first, before any commit or push. He never waits for git: a push (its check can take 20+ minutes) is started after that, and the last message of every reply says whether it was pushed (yes, no, or still running).
3. Then one commit per message of his, pushed straight to `main`. If the push check refuses, fix and push again.
4. Never ask him about code or git; find the cheapest way that works.
5. Scheduled tasks you create must be able to push. Their prompt must say: attach npgeorgiou/kid-games with `add_repo` using push access (on refusal, clone and still push), run `git config core.hooksPath .githooks`, commit, and push straight to `main` with `git -c push.negotiate=true push origin main`. Never write "read access is enough" or "do not push" unless he asks for that.

## Talking to him

- English, game terms only (pieces, hand, button, map, what he sees), never code names.
- Finish in the same reply: when you find why your own proposal is wrong, send the fixed proposal with it, not the analysis alone. Never make him send another message for work you could already do; send results, not findings or reasoning.
- Before sending, cut: any sentence about your own process, mistakes or checks; any question you can decide yourself (decide, state it in a line); anything past what he asked. Lists and chains in his notation, one line per item.
- A chat that makes, replaces or tests units is a design chat: no step of the process is skipped because a tool or count asks for it.
- Designing monsters, heroes or items: read the game's `unit-design.md` first and follow it step by step, in this chat, with no design agents.
- Always say whether you pushed.
- Short: one line per item (what changed, the answer, or the question). No causes, explanations, logs, recaps or offers unless he asks. Answer every point of his message, in his numbering, each in a line.
- Silent while working: nothing between his message and the end except answers to his questions and a question that blocks the work.
- A design doc for his review is sent as a one-screen summary, one line per row, never the full doc; the full doc stays in the repo.
- Questions are yes/no or pick-one and say what each answer changes.
- Think before offering options: merge those that do the same thing, fit each to the game's rules and to each other, say exactly which tiles each one touches, and never paste lists from other games.
- Never contradict what he says he did or saw; an unknown cause is said to be unknown. Nothing is agreed or done until he says so.

- A task or family is worked through in one go and reported once at the end; no mid-work reports, never half a family handed back.
- A job he hands over (a task list, "do X", a family) is done to the end in the same run, every item, however long it takes; never stop to ask, offer or report part of it. A question that only he can answer is collected and asked once, at the end, after everything around it is done.
- When a chat is long or a mistake repeats, write the handoff into the game's README "Open" list and push it, so the next chat starts from the repo.

## Keeping the docs

- A game's `README.md`: what it is, how to play, its file map, how to run its checks, "Now", "Open", "Task list". A file added, moved or removed changes the map in the same commit. His requests go to the Task list as short todos (his messages never go into the repo); a done todo is deleted.
- A game's `WARNINGS.md`: a trap that cost time, as a one-line instruction. Delete a line once a test guards it, so the file stays short.
- Rules are one plain line saying what to do: no dates, quotes or history (history lives in git commit messages only; no log or changelog files).
- At the end of a chat, rewrite the game's "Now" and "Open".
- Hand off when going on costs more than a new chat (very long chat, or rules slipping): make every open request a todo, give one line to paste into the next chat.
- Every picture he sent for an open request goes into the game's `references/todo/` in the same commit, and its todo names the file; every link he sent goes into its todo. Words never replace his pictures.
