# pygame-web-demo

A [pygame-ce](https://pyga.me) game running in the browser: a python that eats
packages from [emscripten-forge](https://emscripten-forge.org).

**Live demo: https://derthorsten.github.io/pygame-web-demo/**

![the python and some packages](screenshot.jpg)

It plays itself until you click. Then the python follows your mouse (or use
the arrow keys). Do not bite yourself. `F` shows the frames per second.

The game is one file, `app/main.py`, and the same file runs on the desktop and
in the browser:

    pixi run play       # natively
    pixi run serve      # in the browser: http://localhost:8000

The only thing the browser needs: a game loop that never returns would freeze
the page, so the frame function is handed to the browser instead.

```python
if sys.platform == "emscripten":
    import pyjs
    pyjs.set_main_loop_callback(frame)   # the browser calls it
else:
    while frame() is not False:          # natively: a loop
        pass
```

The window has no walls: the python leaves at one edge and comes in at the
other one.

The packages are the files of `app/logos/`: one picture per package, all of
them packages of emscripten-forge. Each one shows up once before any comes
again. The logos belong to their projects: [LOGOS.md](LOGOS.md) says whose
they are and where they are from, and so does the `ABOUT` button in the game.

## Deploy your own game

1. Put your game in a directory `app/` with a `main.py` (plus images,
   sounds, ...).
2. Say what the page needs in a `pyproject.toml` (see the one here):

   ```toml
   [tool.pyjs-pack]
   appdir = "app"
   outdir = "site"
   dependencies = ["pygame-ce"]
   pre-main = "pygame"

   [tool.pyjs-pack.page]
   canvas = "fit"
   ```

3. Build the page with [pyjs-pack](https://github.com/DerThorsten/pyjs-pack)
   and look at it:

       pip install pyjs-pack
       pyjs-pack build
       pyjs-pack serve

4. For GitHub Pages: copy `.github/workflows/pages.yml` into your repository
   and set *Settings → Pages → Source* to *GitHub Actions*. Every push to
   `main` then publishes the page.

More packages from emscripten-forge go into `dependencies`
(`["pygame-ce", "numpy"]`). `site/` is static files, so any other static
hosting works too. More options: see the README of pyjs-pack.
