"""The stories of the kit rex, on the real Rex. In the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 python -B ../furb-rex/check.py [NAME]"""
import pathlib, shutil, sys
import door  # first: else `rex` is that of who runs this, and a play can close his panes
from play import prove

if not shutil.which("rex"): sys.exit("no command rex is here, and these stories hold on the real one alone")

def labels(name):
  """Rex shows this name at the tab and at its one pane."""
  return f"""holds/20 test $(rex window list -s $1 --json | grep -c '"label": "{name}"') = 2"""

def clicks(words, line="", button=0):
  """A press on these words, in the first row with them or with that line."""
  return f"""$ rex capture -s $1 -b $1 | awk '/{line or words}/ {{ x = index($0, "{words}") + 1; printf "\\033[<{button};%d;%dM\\033[<{button};%d;%dm", x, NR, x, NR; exit }}' | rex send -s $1 -b $1"""

# A window of furb in a pane that had a name. Rex is slow for its kit, as on a full machine, and `calls` holds what it asked.
START = r"""
$ mkdir slow && printf '#!/bin/sh\necho "$*" >> "%s/calls"\n"%s" "$@"; code=$?\nsleep 0.5\nexit $code\n' "$PWD" "$(command -v rex)" > slow/rex && chmod +x slow/rex
$ rex server run --restore=false >/dev/null 2>&1 &
holds/20 rex --autostart=false whoami
$ rex new furb-check --shell=none --cwd=$P --json -- env "PATH=$P/slow:$PATH" "FURB_HOME=$FURB_HOME" "FURB_ROOT=$FURB_ROOT" "HOME=$HOME" SHELL=/bin/sh sh
name (block:[0-9a-f-]+)
$ rex block rename -s $1 $1 shop; rex block call -s $1 -b $1 resize '{"columns": 200, "rows": 60}'; rex send -s $1 -b $1 furb; rex send-key -s $1 -b $1 enter
""" + labels("shop")
ANEW = r"""$ : > calls; rex send-key -s $1 -b $1 f7
holds/30 grep '^events' calls"""
BEGINS = "run for name in NAMES: await call('furb', {'do': 'begin', 'name': name, 'folder': '.'})"
KEYS = 'holds rex window list -s $1 --json | grep "focused_block_id.*$1"'
ASKED = "rex capture -s $1 -b $1 | grep 'Open furb again when'"
DOOR = "$(rex block ls -s $1 --short=false | grep ' door ' | grep -o 'block:[^ ]*')"

stories = {
  "names": (f"""rex window 14 | A session, its pane and its tab have one name, which he gives in furb or in Rex, also while Rex takes its time, when another session has it and when the window begins anew
{START}
{BEGINS.replace("NAMES", "['roof']")}
$ rex block rename -s $1 $1 roof
{labels("roof2")}
wait 12
$ rex block rename -s $1 $1 roof
wait 1
{labels("roof2")}
{ANEW}
wait 4
{labels("roof2")}
$ rex window rename -s $1 'red door'
{labels("red door")}
holds/20 rex capture -s $1 -b $1 | grep 'Message red door'
$ rex send -s $1 -b $1 '/new' && rex send-key -s $1 -b $1 enter
{labels("main")}
wait 4
{labels("main")}""", ("label if others is None or label in others else", "label if 1 else"), ('if not line["row"] and', "if None and"), ('send("name", line["id"], then=lambda _, why: named(why), name=line["label"])', "pass")),
  "lent": (f"""rex window 9 | A lent window leaves the name of its pane as it is
{START.replace(" sh\n", " FURB_LENT=1 sh\n").replace(labels("shop"), "")}
holds/30 rex capture -s $1 -b $1 | grep 'What should we work on'
wait 4
wait 4
$ :
holds test $(rex window list -s $1 --json | grep -c '"label": "shop"') = 1""", ('or "FURB_LENT" in os.environ', "")),
  "agents": (f"""rex window 9 | The agents that he names in a setting open below each other beside his window and take no key, and one that he closed stays closed
{START}
do {{"do": "set", "name": "kits.rex.agents", "value": ["door"], "place": "person"}}
{BEGINS.replace("NAMES", "['door']")}
holds/20 rex block call -s {DOOR} -b {DOOR} resize '{{"columns": 100, "rows": 60}}'
{BEGINS.replace("NAMES", "['door2']")}
holds/20 rex block ls -s $1 --json | grep '"door2"'
holds test $(rex window list -s $1 --json | grep -c '"layers"') = 1
{KEYS}
$ rex block close -s {DOOR} {DOOR}
wait 4
{ANEW}
{BEGINS.replace("NAMES", "['door3']")}
holds/30 rex block ls -s $1 --json | grep '"door3"'
holds ! rex block ls -s $1 --json | grep '"door"'""", ("opens(s, False)", "opens(s, True)"), ("WIDE, TALL = 110", "WIDE, TALL = 999"), ('keeps(line["gone"], "closed")', "pass")),
  "commands": (f"""rex window 9 | An agent runs a command in a pane beside the window, which takes no key, a person types in it, and the agent gets its exit code
{START}
run p = await pane('read x; echo got $x; exit 3', label='build')\\nawait p.type('door')\\nprint('It ended with', await p.ended())\\nawait p.screen()
see/20 It ended with 3
see/20 got door
{KEYS}
run p = await pane('', 'tab')\\nawait p.type('exit 7')\\nprint('The shell ended with', await p.ended())
see/20 The shell ended with 7
holds ! echo '{{"close": 1}}' | REX_BLOCK=$1 python3 "$FURB_HOME/kits/rex/look.py"
{labels("shop")}
run await pane('sleep 60', 'tab', label='logs')
{labels("logs")}""", ("str(bool(focus)).lower()", '"true"'), ("$(rex wait", "$(echo rex wait"), ("== os.getpgid(os.getppid())", "!= 0"), ('== "run" and label', '== "tab"')),
  "opens": (f"""rex window 9 | A right click opens a session beside the window, one key opens an agent there or goes to its pane, and an agent opens a session by its name, also by an older one
{START}
{BEGINS.replace("NAMES", "('roof', 'loft', 'barn')")}
wait 1
{clicks("now", "now *▸")}
wait 1
{clicks("barn", "barn *now", button=2)}
holds/20 rex capture -s $1 -b $1 | grep 'Open in a pane'
{clicks("Open in a pane")}
holds/20 rex block ls -s $1 --json | grep '"barn"'
$ rex send-key -s $1 -b $1 ctrl+o
holds/20 rex capture -s $1 -b $1 | grep 'Choose a session'
$ rex send-key -s $1 -b $1 ctrl+o
holds/4 ! rex capture -s $1 -b $1 | grep 'Choose a session'
holds/20 rex block ls -s $1 --json | grep '"roof"'
$ rex send-key -s $1 -b $1 ctrl+o ctrl+o
wait 5
do {{"do": "name", "in": "loft", "name": "attic"}}
run await open_session('loft')
holds/20 rex block ls -s $1 --json | grep '"attic"'
holds test $(rex block ls -s $1 --json | grep -c '"roof"') = 1""", ("if (at := shows_furb(pane)) and", "if None and"), ('is_past("rex")', "pass"), ('"goes", "near"', '"goes"')),
  "hands-on.panes": (f"""rex window 9 | A pane closes once another session has its work, and stays while that one asks or a draft stands in it
{START}
{BEGINS.replace("NAMES", "['loft']")}
run while any(id[:4] == 'bash' for id in calls): await asyncio.sleep(0.1)\\nawait hand_on('loft', 'Paint it red')
see/20 does not have it yet
$ rex send -s $1 -b $1 'half a thought'
model answer('I have it', [*asks][0])
run await hand_on('loft', 'Paint it red, RAL 3020')
holds/20 rex capture -s $1 -b $1 | grep 'goes on in loft. Your draft'
$ rex send-key -s $1 -b $1 ctrl+u; sleep 1
run say('/close_pane loft', about='/')
holds/20 ! rex capture -s $1 -b $1""", ('state("draft").text', "None"), ("if not re.match", "if None and re.match")),
  "back": (f"""rex window 9 | Rex opens furb again where it stood when it restarts, once he said yes to it. What he wrote in init.lua stays, and a no is final
$ mkdir -p "$HOME/.config/rex" && echo 'rex.bind("ctrl+b>c", "client.tab.new")' > "$HOME/.config/rex/init.lua"
{START.replace("--restore=false >/dev/null 2>&1 &", ">/dev/null 2>&1 & echo $! > server")}
holds/30 {ASKED}
wait 1
{clicks("no", "Open furb again")}
{ANEW}
wait 5
holds ! {ASKED}
$ rex send -s $1 -b $1 /reopen_after_restart; rex send-key -s $1 -b $1 enter
holds/20 rex block call -s $1 -b $1 program_resume_records | grep '"trusted"'
holds test $(grep -c '^rex' "$HOME/.config/rex/init.lua") = 4
holds/20 test "$(grep -c '"resume"' "$HOME"/Library/App*/rex/servers/*/snapshot/blocks/*/*/state.json)" = 1
$ kill -9 $(cat server); sleep 1; rex server run >/dev/null 2>&1 &
holds/20 rex block call -s $1 -b $1 process | grep '"name":"furb"'""", ('me.notes.get("rex.back")', "None"), ('"no_rule" and', "None and")),
}
prove(str(pathlib.Path(__file__).parent), {f"{name} {n}".removesuffix(" 1"): (text, fault) for name, (text, *faults) in stories.items() for n, fault in enumerate(faults, 1)})
