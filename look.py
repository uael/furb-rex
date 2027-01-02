"""rex: what both sides ask of `rex`, the command of the terminal Rex. As a program beside a window it keeps one name for the pane and its session, and opens others."""
import fcntl, json, os, re, shutil, subprocess, sys, tempfile, threading, time

HERE = os.environ.get("REX_BLOCK", "")  # the pane of a window, or of where the daemon began
WIDE, TALL = 110, 36
NOBODYS = re.compile(r"shell|(Block|Window) [0-9a-f]{8}")  # what Rex calls a pane or a tab that has no name

def rex(*words, ok=(0,), said=""):
  try: got = subprocess.run(["rex", *words], input=said, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=9, universal_newlines=True)
  except FileNotFoundError: raise ValueError("no command rex is here: Rex, the terminal, brings it")
  except subprocess.TimeoutExpired: raise ValueError("rex %s had no answer within 9 seconds" % words[0])
  if got.returncode not in ok: raise ValueError(got.stderr.strip().split("\n")[0] or "rex %s ended with %d" % (words[0], got.returncode))
  return got.stdout

def of(pane, method):
  """What a pane says of itself, and nothing when it is gone."""
  said = rex("block", "call", "-s", pane, "-b", pane, method, ok=(0, 1, 2, 3)) if pane else ""
  return json.loads(said) if said[:1] == "{" else {}

def panes(session): return json.loads(rex("block", "ls", "-s", session, "--json"))["blocks"]

def shows_furb(pane):
  """The folder in which a window of furb runs in this pane, or nothing."""
  now = of(pane, "process").get("foreground") or {}
  return "furb" in (now.get("name"), os.path.basename(now.get("argv0", ""))) and os.path.realpath(now["cwd"])

def window(name, folder="."):
  """The pane in which a person sees the session of this name, which works in or below the folder of that window."""
  for pane in re.findall(rf"(?m)(block:\S+) +\S+ +{re.escape(name)} +\S+ +\S+$", rex("block", "ls", "-A", "--short=false")):
    if (at := shows_furb(pane)) and (os.path.realpath(folder) + "/").startswith(at.rstrip("/") + "/"): return pane
  return ""

def opens(words, beside="", side="", focus=False, label="", folder=".", below=False, stays=True):
  """[the pane that runs these words, whether it is a tab]. With below it goes under the windows of furb that stand beside this one already."""
  if side not in ("", "right", "left", "above", "below", "tab"): raise ValueError("side is right, left, above, below or tab, and not " + side)
  tab = {one["block_id"]: one["window_id"] for one in panes(beside)} if below and beside else {}
  column = sorted((of(one, "size").get("rows", 0), one) for one in tab if one != beside and tab[one] == tab[beside] and shows_furb(one))
  if column and not side: beside, side = column[-1][1], "below" if column[-1][0] >= TALL else "tab"
  if not side: side = "right" if of(beside, "size").get("columns", 0) >= WIDE else "tab"
  at = ["run", *(["-s", beside] if beside else [])] if side == "tab" or not beside else ["split", "-s", beside, "-b", beside, "--split=" + side]
  moved = ["--env=" + name for name in ("FURB_HOME", "FURB_ROOT") if os.environ.get(name)]  # a pane begins with the environment of a login
  pane = rex(*at, "--cwd=" + os.path.abspath(folder), "--focus=" + str(bool(focus)).lower(), *["--label=" + label] * bool(label), *["--keep-open"] * stays, *moved, *(["--", *words] if words else ["--", os.environ.get("SHELL", "sh")] * (at[0] == "run"))).strip()  # a tab wants one
  if at[0] == "run" and label: rex("window", "rename", "-s", pane, "--", next(one["window_id"] for one in panes(pane) if one["block_id"] == pane), label)  # else its tab has none
  return [pane, at[0] == "run"]

def brings(session, name, folder, beside, focus):
  """[the pane in which a person sees this session, whether it is a new tab]: the one that it has, or else a new one."""
  with open(os.path.join(tempfile.gettempdir(), "furb-rex"), "w") as one:
    fcntl.flock(one, fcntl.LOCK_EX)
    if not (pane := window(name, folder)):
      made, end = opens([shutil.which("furb") or "furb", session], beside, "", focus, name, folder, below=True, stays=False), time.monotonic() + 5
      while not shows_furb(made[0]) and time.monotonic() < end: time.sleep(0.1)
      return made
    if focus and pane != HERE: rex("focus", "-s", pane, pane)
    return [pane, False]

RULES = """
-- After a restart Rex opens each furb again where it stood.
rex.set("resume.trust.furb", { command = { "furb", rex.match.id } })
rex.set("resume.trust.furb-home", { command = { "furb", "--home", rex.match.under("~"), rex.match.id } })
rex.set("resume.trust.furb-at", { command = { "furb", "--at", rex.match.name, rex.match.id } })
"""
WHY = {"no_rule": "no rule in init.lua fits", "program_differs": "another furb runs here", "wrapped": "it runs inside another program"}

def back():
  """The command that opens this window again, once furb told Rex, and why Rex would not run it."""
  one = next((one for one in of(HERE, "program_resume_records").get("records", []) if one["program"] == "furb"), {})
  return one.get("command", [""]), one.get("untrusted_reason", "")

def rules():
  """His init.lua, and what stands in it. Nothing is added to one with a mistake."""
  said = json.loads(rex("config", "check", "--json", ok=(0, 1)))
  path = said["path"]
  for one in said["diagnostics"]:
    if one["severity"] == "error": raise ValueError(one["message"])
  return path, open(path).read() if os.path.exists(path) else ""

def trusts():
  """Add the rules to his init.lua. Those that do not hold go again."""
  (path, had), (command, why) = rules(), back()
  def puts(text):
    with open(path, "w") as file: file.write(text)
    rex("config", "reload")
  if why == "no_rule" and "resume.trust.furb" not in had:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    home = os.path.dirname(command[2]) if command[1] == "--home" else "~"  # one below ~ is the usual
    puts(had + RULES.replace("~", "~" if (home + "/").startswith(os.path.realpath(os.path.expanduser("~")) + "/") else home))
    why = back()[1]
    if why: puts(had)
  if not command[0]: raise ValueError("Rex did not hear from this window how to open it again. Close furb and start it again in this pane, or take a newer Rex")
  if why: raise ValueError(" ".join(command) + ": " + WHY.get(why, why.replace("_", " ")))
  emit(back=path)

def offers():
  """Ask him once, where only the rules are missing."""
  for _ in range(9):
    time.sleep(2)  # the window tells Rex with its first page
    try:
      command, why = back()
      if command[0]: return command[0] == "furb" and why == "no_rule" and "resume.trust.furb" not in rules()[1] and emit(asks=True)
    except ValueError: pass  # Rex had no answer, or his init.lua has a mistake

# What a verb of an agent does. It goes by here and never by his bash(), which a wall can keep from the socket of Rex.

def own(name): return os.path.join(os.environ["FURB_HOME"], "sessions", os.environ["FURB_SESSION"], "tmp", name)

def once(mark):
  """furb asks again for what was on its way when it was killed, and nobody types or opens that twice."""
  try: open(own(".rex " + mark), "x").close()
  except FileExistsError: raise ValueError("furb ended while this was on its way to Rex. Look at screen() before you do it again")

def runs(mark, command, name, side, focus, label):
  once(mark)
  made = opens(["sh", "-c", command] if command else [], window(name), side, focus, label)[:1]
  open(own(made[0]), "a").close()  # ended() waits for the code there
  subprocess.Popen(["sh", "-c", 'code=$(rex wait --json -s "$1" "$1"); echo "${code:-lost}" > "$0"', own(made[0]), made[0]], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
  return made
def reads(pane): return ["pane " + pane, rex("capture", "-s", pane, "-b", pane, "--trim", "--unwrap")]  # an id finds its session too, wherever a person moved it
def types(mark, pane, text, *keys):
  once(mark)
  for at in range(0, len(text), 200000): rex("send", "-s", pane, "-b", pane, said=text[at:at + 200000])  # Rex takes 1 MiB at once
  if keys: rex("send-key", "-s", pane, "-b", pane, *keys)
def closes(pane): rex("block", "close", "-s", pane, pane)
def desktop(what):
  path = os.path.abspath(os.path.expanduser(what))
  rex("open", what if "://" in what or re.match(r"[a-zA-Z][\w+.-]+:", what) and not os.path.exists(path) else path)
def shows(session, name, folder, by, focus): return brings(session, name, folder, window(by), focus)[:1]

# Beside a window: each side says a line of JSON.

opened, ears = {}, []
its = {"id": "", "name": ""}  # the session in view, and the one name that it and its pane are to have
seen, names, alone = {}, set(), threading.Lock()  # what stood at the pane and at its tab at the last look, and each name that both had since

def emit(**line): print(json.dumps(line) + "\n", end="", flush=True)  # one write, since two threads speak

def here():
  """Whether the window runs in this pane now: all that began in a pane has the variable."""
  return (of(HERE, "process").get("foreground") or {}).get("pid") == os.getpgid(os.getppid())

def labels(id="", name="", others=None):
  """Bring the session, its pane, and a tab with that pane alone to one name. A label that the kit did not write is news.
  With others furb gave the name: the first look takes that of the pane, unless one of these others left it."""
  with alone:  # else a look of the other thread would take a rename under way for his word
    was = dict(its)
    if name: its.update(id=id, name=" ".join(name.split())[:128].strip())
    now = json.loads(rex("window", "list", "-s", HERE, "--json"))
    tab, blocks = next((tab, blocks) for tab in now["windows"] for blocks in [[one for layer in tab["layers"] for one in layer["blocks"]]] if any(one["block_id"] == HERE for one in blocks))
    at = {"block": next(one["label"] for one in blocks if one["block_id"] == HERE), **({"window": tab["label"]} if len(blocks) == 1 else {})}
    before = at["block"]
    his = next((label for what, label in at.items() if not NOBODYS.fullmatch(label) and label not in (was["name"], its["name"], seen.get(what, label if others is None or label in others else ""))), "")
    if not its["name"] or "FURB_LENT" in os.environ: return now["session_id"]
    if {*at.values()} == {its["name"]} or here():  # else another window has the pane now, and what stands there is of that one
      if his: emit(label=his, id=was["id"] or its["id"])
      if his and was["id"] in ("", its["id"]): its["name"] = his
      names.update((was["name"], its["name"]))
      for what, label in at.items():
        if label != its["name"] and (what == "block" or label in names or label == before or NOBODYS.fullmatch(label)): rex(what, "rename", "-s", HERE, "--", HERE if what == "block" else tab["window_id"], its["name"]); at[what] = its["name"]
    seen.update(at)
    return now["session_id"]

def watch():
  while True:
    try: follows()
    except (ValueError, LookupError, StopIteration): pass  # Rex had no answer
    for one in ears: one.kill()
    time.sleep(1)

def follows():
  """Hear what he does in Rex, until he moved the pane to another session of it."""
  at = labels()
  ears[:] = [subprocess.Popen(["rex", "events", "-s", at, "--json"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)]
  for line in ears[0].stdout:
    event = json.loads(line)["payload"].get("event", {})
    if event.get("type") == "block_closed" and event["payload"]["block_id"] in opened:
      time.sleep(1)  # a tab that closes takes its panes one after the other, and then he closed none of them
      if of(HERE, "process").get("foreground"): emit(gone=opened.pop(event["payload"]["block_id"]))
    if event.get("type") == "session_view_changed" and labels() != at: return

def does(said):
  if "close" in said: return here() and rex("block", "close", "-s", HERE, HERE)
  if "back" in said: return trusts()
  if "open" not in said: return labels(said["id"], said["name"], said["others"])
  pane, tab = brings(said["open"], said["name"], said["folder"], HERE, said["focus"])
  if pane != HERE: opened[pane] = said["open"]
  if tab or pane == HERE: emit(**{"tab" if tab else "here": said["name"]})

if __name__ == "__main__":
  try: there = HERE and here()
  except ValueError: there = True  # Rex had no answer, and each later look asks again
  if not there: sys.exit("this window stands in no pane of Rex, so open furb there")
  for one in watch, offers: threading.Thread(target=one, daemon=True).start()
  for line in sys.stdin:
    try: does(json.loads(line))
    except (ValueError, LookupError, StopIteration, OSError) as why: emit(why=str(why))
  for one in ears: one.kill()
