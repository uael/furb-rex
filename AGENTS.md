# The kit rex: a pane beside the window

It calls the command `rex` (86). The skill of Rex alone (60): each agent learns its words again. A copy of an agent in each pane (40): the window of furb shows them all.

## The pane of an agent

`window.py` acts where the person sits, since the daemon knows no pane of his and can run on another machine.

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| What stands in the pane | One more window of the session, by `furb` with its id | 92. The log of the agent, followed by a command (35): nobody can talk there |
| Who knows which pane an agent has | Rex: `window()` finds the one with the name of the session in which a furb runs, under a lock for all windows of this machine | 90 for `panes.json` in the state folder of the kit, which stood here before. The state of one window (40): two windows open two panes. The label of the pane (45): a person renames it, but that now renames the session too |
| Did he close it, or did it go with the tab | It is gone while the pane of the window beside it stands: he closed it, and it stays closed, by the note `rex.<id>` | 88. Each pane that is gone (30): the setting does nothing once he closed a tab |
| Where the next one goes | At the right, then below in that column while each keeps 18 rows, then a tab. A window under 110 columns is not cut | 86. Always beside (30): strips that nobody can read. Always tabs (55): he asked to see them beside his work |

- Rex keeps a pane whose program failed at its start, by `--keep-open`, so that a person can read why.

## One name for a session and its pane

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| Who keeps the names equal | `look.py` beside each window: it hears `rex events`, and `window.py` gives it the name of the session with each state. One that furb itself gave, as `main2`, gives way at the first look to the label of the pane, until somebody spoke there (`others`) | 88. The kit (60): what he renames in Rex reaches no session, since a window sends nothing without a key of his. The daemon (30): it knows no pane |
| Which name wins | The one that changed since both were last the same. That of the session when both changed, and at the first sight of a pane. A label that the kit wrote, or that is the name already, is no word of his | 90. Always that of the session (45): a name given in Rex is undone. Each label at the first sight (5): a window that began anew sent the name back, and with a number more each time where another one had it |
| Whose pane it is | That of the window whose process group is in front there (`here()`) | 92. `REX_BLOCK` alone (10): a window that an agent begins has that of the pane in which the daemon began, so it would rename and close a pane of the person |
| The tab | It has the name of the pane while that is alone in it | 86. Never the tab (40): the lists of Rex show tabs |

## Back after a restart of Rex

The window tells Rex by OSC 7577 how it is opened again. Rex does that only by a rule in the init.lua of the person, and ships none for furb.

- It asks once for all windows, and a no is final (86). Unasked (30): it is his file, and what it names runs with no press of his.
- Rex says `trusted` up to 0.6 s before it has saved that, and after a crash in between a plain shell stands there. So a play waits for `resume` in the one `state.json` of its pane.

## Back, and on

- `hand_on()` waits for `I have it` (90). A pane that closes once the words are sent (20) can leave work that nobody has. What still runs refuses it, unless `leave=True` (85): a session with a server could else never hand its work on.
- The pane closes by `/close_pane`, given with `about="/"`: each window closes its own, and one with a draft stays and says so (88). By `$REX_BLOCK` of the agent (15): that is the pane in which the daemon began.
- A pane has the environment of a login, so `opens()` gives it `FURB_HOME` and `FURB_ROOT` when they are set, and `brings()` names furb by its whole path. Else a test opens a session in the real home of the person.

## What Rex takes from a program, seen on 1.0.1

- The status by OSC 7501 shows in the list of sessions and at a tab that is not in front, and macOS tells it by a setting of Rex. The window asks `OSC 7501 ; ?` at its start, and calls by OSC 9 and a bell only where no answer came (90): both always (20) tell one question twice.
- `rex block call -s S -b B program_status` gives what a program reports. Try it with `working` alone: `blocked` can bring a notice to the person.
- A probe goes behind `check/door.py` of furb, with `rex server run &` first, at its usual place, which alone `rex config` asks. `rex new NAME --shell=none --json -- PROGRAM` begins a session there: `/usr/bin/login` may not run.
