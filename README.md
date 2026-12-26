# Rex panes, a kit of [furb](https://github.com/uael/furb2)

For [Rex](https://www.superlogical.com/rex), the terminal. An agent runs a server, an editor or a report in a pane beside your window, where you see it and type in it, and brings a session back in a pane of its own. ctrl+o opens an agent beside your window, or goes to the pane that it has. A session and its pane have one name. When Rex restarts, furb stands again where it stood, once you said yes to it: it asks once, and `/reopen` does the same later.

To begin, type `/install uael/furb-rex`.

Try this first: write `Open top in a pane`. It runs beside your window, and takes your keys once you click there.

`check.py` holds its laws, on the real Rex. In the folder of furb: `PYTHONPATH=check uv run -q --no-project -p 3.14 python -B ~/.furb/home/kits/rex/check.py`
