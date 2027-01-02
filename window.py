"""rex, in the window: ctrl+o shows an agent in a pane of Rex beside this window, as one more view of its session, and a session and its pane have one name."""
import re

told = {}  # what look.py heard last: the name in view, and each agent whose pane opened by itself

def heard(line):
  """A line of look.py, or None at its end."""
  if not line: return
  if "label" in line: send("name", line["id"], then=lambda _, why: named(why), name=line["label"])
  if "gone" in line: keeps(line["gone"], "closed")
  if "here" in line: notice(f"This pane shows {line['here']} already")
  if "tab" in line: notice(f"{line['tab']} opened in a tab of its own, since a pane here would be too small", stay=12)
  if "asks" in line: told["asks"] = True
  if "back" in line: keeps("back", "yes"); notice(f"Rex opens furb again here after a restart, by the rules in {line['back']}", stay=20)
  if "why" in line: notice(f"Rex did not do it: {line['why']}", "bad", 20)

its = Program("", heard, "python3", "-B", f"{me.kits['rex']['folder']}/look.py")  # where he sits

def named(why):
  """The session has the name that he wrote in Rex, or another one when somebody has that: its next state tells the pane. Refused, it keeps its own, and the pane gets it back."""
  told["name"] = None
  if why: notice(f"The session keeps its name: {why}", "bad", 20); goes_on(None)

@on("kept")
def _(line):
  if not line["row"] and told.get("name", "") is None: goes_on(None)  # it had that name, so no state comes

def keeps(id, value):
  """That he closed the pane of an agent, for each window and the next one."""
  if me.notes.get(f"rex.{id}") != value: note(f"rex.{id}", value)

def asks(**line):
  is_past("rex")
  if its.ends: return notice(f"Rex cannot do it: {its.why}", "bad", 20)
  its.say(**line)

def opens(s, focus=True):
  asks(open=s["id"], name=s["name"], folder=s["folder"], focus=focus)

@on("state", "view", "notes")
def goes_on(_):
  """The pane takes the name of the session in view, and the agents that the setting names open beside the session of the person."""
  if its.ends or not (own := stands.get(view.id)): return
  if [view.id, own["name"]] != [told.get("view"), told.get("name")]:
    told.update(view=view.id, name=own["name"])
    new = not own.get("first") and re.fullmatch(r"main\d*", own["name"])  # furb called it so, and nobody spoke to it yet
    its.say(id=view.id, name=own["name"], others=[s["name"] for s in stands.values() if s is not own] if new else None)
  for s in [] if own["by"] in stands else [*stands.values()]:
    if s["project"] != own["project"] or s["by"] not in stands or not any(re.fullmatch(re.escape(one_) + r"-?\d*", s["name"]) for one_ in settings.get("agents") or []): continue
    if s["does"] == "ended": keeps(s["id"], None)
    elif s["id"] not in told and not me.notes.get(f"rex.{s['id']}"): told[s["id"]] = True; opens(s, False)

@key("ctrl+o")
def beside():
  """Open the session in view, or the one where you stand in the list, in a pane of Rex beside this window"""
  v = holder()
  at = v.name == "Sessions" and v.here() and v.here().name
  if not at and stands.get(view.id, {}).get("by") not in stands:
    show_view("Sessions", at=next((s["id"] for s in stands.values() if s["by"] == view.id and s["does"] != "ended"), ""))
    return notice("Choose a session: ctrl+o opens it in a pane", stay=20, of="rex")
  keys.on = ""
  opens(next(s for s in [*stands.values(), *(given("sessions", 20, folder=None, ended=True) or [])] if s["id"] == (at or view.id)))

@menu("goes", "near")
def _(id): return [("open in a pane", lambda: opens(stands[id]))] if id in stands else []

@command
def close_pane(goes_on_in=""):
  """Close this pane of Rex. The session goes on, and so does all that runs in it"""
  if state("draft").text: return notice(f"{f'All work goes on in {goes_on_in}. ' * bool(goes_on_in)}Your draft stands here, so this pane stays open", stay=60)
  asks(close=1)

@draws("input")
def again_(below):
  """One question for all windows, answered once."""
  if "asks" not in told or me.notes.get("rex.back"): return below()
  return column(text(("  Open furb again when Rex restarts?  ", "dim"), ("yes, add it to init.lua", "link", "rex_back yes"), "  ", ("no", "link", "rex_back no")), below())

@press("rex_back", tip="click to answer. /reopen_after_restart does it later")
def _(said):
  told.pop("asks", 0)
  reopen_after_restart() if said == "yes" else keeps("back", "no")

@command
def reopen_after_restart():
  """Let Rex open furb again in its panes after a restart, by rules in its init.lua"""
  asks(back=1)
