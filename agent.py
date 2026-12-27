"""rex: runs a command or a session of furb in a pane of Rex, his terminal, where a person sees it and types, and opens files on his desktop."""
import shlex

class Pane:
  """A pane, by its id. It outlives you and furb."""
  def __init__(self, id): self.id = id
  def __repr__(self): return f"Pane({self.id!r})"
  def screen(self, show=None):
    """What it shows, with what scrolled away. You read its last 60 lines, or what show picks."""
    return self._rex("capture {} --trim --unwrap", show=show or span(-60))
  def type(self, text, enter=True): return self._rex("send {}" + " && rex send-key {} enter" * enter, text)
  def press(self, *keys):
    """Press keys there, such as "ctrl+c"."""
    return self._rex("send-key {} " + shlex.join(keys))
  def close(self): return self._rex("block close {}", at="-s {0} {0}")
  def ended(self, timeout=3600):
    """The exit code of its command, once that ended."""
    return self._rex("wait --json {}", at="-s {0} {0}", timeout=timeout, made=_code)
  def _rex(self, line, stdin="", at="-s {0} -b {0}", timeout=30, made=None, show=None):
    line = "rex " + line.replace("{}", at.format(shlex.quote(self.id)))  # an id finds its session too, wherever a person moved it
    return call("bash", line, stdin, timeout, me.cwd, None if made else (0,), made=made or Out, show=show)

def pane(command: str = "", side: typing.Literal["", "right", "left", "above", "below", "tab"] = "", focus=False, label=""):
  """Run a command, or a shell with none, in a pane beside the window that shows you, for a Pane p. With no side it stands at the right while the window keeps room to read, else in a tab. With focus it takes the keys of the person. close() it once nobody needs it. schedule() can call it for a report at an hour."""
  return call("look", "rex", "runs", [command, me.name, side, focus, label], made=Pane)

async def open_session(name: str, folder="", model="", focus=True):
  """Open a session of furb for a person in a pane with its name: one that was before, by its name, an older one or its id, or with a folder a new one that works there. It takes words at once."""
  if folder: one = await call("furb", {"do": "begin", "name": name, "folder": folder, "model": model})
  else:
    id = (await call("furb", {"do": "past", "in": name, "before": 1, "most": 1}))["in"]  # furb knows its older names
    one = next(one for one in await call("furb", {"do": "sessions", "ended": True}) if one["id"] == id)
  return await call("look", "rex", "shows", [one["id"], one["name"], one["folder"], me.name, focus], made=Pane)

async def hand_on(session: str, work: str, leave=False):
  """Give all your work to another session, for a person who goes on there. work says what is open, what is decided and where it stands. Once that one has it, the pane of this session closes by itself. leave=True leaves here what still runs."""
  runs = [id for id in calls if re.match("bash|ask", id)]
  if runs and not leave: raise Refused(f"{', '.join(runs)} still runs: let it end, stop it, or leave it here by leave=True")
  said = await ask(str, f"Another session hands its work on to you, and its person goes on with you. Read it, then answer `I have it`, or else what is missing.\n\n{work}", session)
  if not re.match(r"\W*I have it\b", said, re.I): raise Refused(f"{session} does not have it yet, so this session stays open: {said.strip()}")
  say(f"/close_pane {session}", about="/")
  return said

def open_on_desktop(what: str):
  """Open a file, an image or an address on the computer where the person sits, wherever furb runs."""
  return bash(f"rex open {shlex.quote(what)}", timeout=60)

def _code(_, text, *more):
  if not (found := re.search(r'"exit_code":\s*(\d+)', text)): raise Refused(text.strip())
  return int(found[1])
