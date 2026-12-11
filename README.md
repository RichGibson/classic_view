# Classic View

A 1990-era Classic Mac desktop view of a folder, in your web browser. Folders open in
windows you can drag, resize and zoom. Pictures open in MacPaint styled window, notes and
Markdown in a MacWrite style, PDFs in their own window. LightBurn projects show their
preview picture and layer settings. There is a clock with a calendar, too.

![Classic View showing folder windows in icon and list views, a LightBurn project with its layer table, and a folder of picture thumbnails](docs/screenshot.png)

## Use it

Clone Classic View into the folder you want to look at, and start it:

```
cd ~/MyStuff
git clone https://github.com/RichGibson/classic_view.git
python3 classic_view/serve.py
```

Then open <http://localhost:8000/>. Press Ctrl-C in the terminal to stop.

- Another port: `python3 classic_view/serve.py 8080`
- Some other folder: `python3 classic_view/serve.py 8000 ~/Pictures`

The `classic_view` folder itself is hidden from the desktop, and so is
anything whose name starts with a dot. Only your own computer can connect,
unless you use `--tailscale` (below).
You need Python 3.7 or later and nothing else: no installs, no build step.

## Open it from your other devices (Tailscale)

If the computer is on a [Tailscale](https://tailscale.com) network:

```
python3 classic_view/serve.py --tailscale
```

It prints a second address like `http://100.x.y.z:8000/`. Open that on any
device on your tailnet; the machine's Tailscale name works too
(`http://my-mac:8000/` with MagicDNS). It isn't reachable from the rest of your
local network or the internet. Anyone on your tailnet can see and download
the files in the folder, but nothing can be changed or deleted from the desktop.

`--host ADDRESS` listens on any other address instead, such as `0.0.0.0` for
every network the computer is on. Only do that on a network you trust.

## Change it

- **Pinned shortcuts** in the top window: `templates/pinned.html`. A link with
  `data-port="8096"` opens that port on the same machine (the sample points at
  a Jellyfin media server).
- **Read Me and About windows**: `templates/readme.html` and
  `templates/about.html`.
- **Text sizes**: the five settings at the top of the `<style>` section of
  `index.html`. Everything else (look and behavior) is in `index.html` too.

## License and credits

Classic View is MIT licensed (`LICENSE`). It includes:

- Font: Chicago Kare by Duane King, MIT license (`fonts/LICENSE`).
- Styles: system.css by sakofchit, MIT license (`system/LICENSE`).
- Markdown: marked, MIT license (notice inside `system/marked.umd.js`).

Not affiliated with or endorsed by Apple.
