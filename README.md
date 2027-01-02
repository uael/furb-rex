# Rex

Opens your agents in panes of the terminal Rex. Ctrl+O puts one beside your window. Agents can also run a server, an editor or a session in a pane, where you see it and type.

<img src="window.webp" width="760" alt="Two panes of Rex. On the left somebody asks why a page is slow. On the right is the reader that the agent began for it.">

It's a kit for [furb](https://github.com/uael/furb). In a session, type:

```
/install rex
```

If furb isn't running in [Rex](https://www.superlogical.com/rex) yet, quit it and start it again there. Then write `Open top in a pane`. It runs beside your window, and you can click into it and type.

| To | Do |
| --- | --- |
| open one of your agents beside your window | press `ctrl+o`, choose the agent and press `ctrl+o` again. If it has a pane already, you go there |
| open another session in a pane | right-click it in the list of sessions and choose `Open in a pane` |
| close this pane | type `/close_pane`. The session goes on without it |
| get furb back after Rex restarts | say yes when furb asks, soon after its first start in Rex, or type `/reopen_after_restart` later |

Agents can also read what a pane shows, type there, hand their work to another session, and open a file or a web page on your desktop.

A session and its pane have the same name. Rename one, and the other follows.

## Limits

- If your window has fewer than 110 columns, a pane opens as a tab.
- `/close_pane` leaves the pane open while a message that you haven't sent stands in it.
- To open again after a restart, furb adds three rules at the end of your `init.lua` for Rex. It asks you first.
