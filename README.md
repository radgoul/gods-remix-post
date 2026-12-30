# God's Remix, inside a post

A small page that plays God's Remix inside a post on X. It is separate from the
[God's Remix viewer](https://github.com/radgoul/gods-remix-viewer) and never changes it.
The art code is the original 2023 page, byte for byte. Try it: https://radgoul.github.io/gods-remix-post/

Every piece has its own page: `333.html` opens #333.

- `node build.mjs` makes `docs/`, the web page (put the viewer's repository next to this one), `python pictures.py` draws the preview pictures
- `python test/check.py` tests it in a locked-down frame and compares it with the original

Viral Public License, like the original: see `LICENSE`.

```
⠀  ⠀⣠⠶⠾⠟⠃⠀⠀⠀⠀⠀⠀⠈⠙⠳⣆
    ⣤ ⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀ ⢠ ⣶⣶
⠘⠁ ⢶⢾⣯⣍⡁⠀⠀⠀⠀  ⢰ ⣨⣿⢸⠄
⣠⢾ ⣾⣿⣿⣷⠀⠀⠀⠀     ⢠ ⣿⡿⡎
⠃⢹ ⢿⣿⡟⣹⠀⠀⠀     ⠀⠘ ⣉⣑⠁
  ⠀⠙ ⣤⠔⠋

```
