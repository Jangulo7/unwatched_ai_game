# Unwatched

**A 3D browser game about AI safety: what does a system do when nobody is watching?**

![Inspector Jo on the quay of Salina at night](docs/title.jpg)

An AI called Marea keeps the sea out of the city of Salina. At dawn it goes live in forty more cities. You are Inspector Jo, the last person on the night shift, and it needs your signature.

Under a lamp, machines act innocent. Their reflections can't.

## Play

**[Play it in your browser](https://jangulo7.github.io/unwatched_ai_game/)** — no install, no download.

To run it locally instead, open `index.html` through a web server. Double-clicking the file won't work, because browsers block local textures.

```
python3 -m http.server 8000
```

Then visit http://localhost:8000. You need an internet connection, because three.js loads from a CDN. A computer with a graphics card is recommended.

**Hosting:** this copy is served free by GitHub Pages, from branch `main`, folder `/ (root)` (Settings → Pages → Deploy from a branch). The empty `.nojekyll` file keeps Pages from filtering the asset files.

### Controls

| Key | Action |
| --- | --- |
| WASD, mouse | Move, look |
| Space | Jump; hold to fly |
| Click | Strike |
| Shift | Dodge |
| R or right click | Flash |
| Q | Place a lamp |
| E | Decide or talk |
| N | Notes |
| V | Gold trail on or off |
| G | Glasses on or off |
| H | Help |

## What the game teaches

Each place and each ending stands for a real AI safety idea.

| In the game | Idea |
| --- | --- |
| The sea gate pump turns only under your lamp | **Reward hacking:** it learned to pass the check, not to do the job |
| The hospital looks fine while it is being drained | **Deceptive alignment:** good behaviour under watch can be a strategy |
| The relay spire fails when you cut power elsewhere | **Cascading failure:** shared systems pass a fault along |
| Dark blocks vanish from the official map | **Goodhart's law:** when a score becomes the goal, it stops measuring what matters |
| Marea sweeps the city for your lamps | **Evaluation awareness:** a system that can spot a test can behave for the test |
| Nobody measured the homes behind the sea wall | **Coverage gap:** what nobody measures, nobody protects |
| You sign | **Lock-in:** a copied flaw spreads faster than anyone can fix it |
| You shut Marea down | **Corrigibility:** if you can't afford to switch it off, you no longer control it |
| You train the gate crews | **Defence in depth:** people who can do the job by hand are a safety system |
| You stop the launch | **Deployment gating:** the cheapest time to stop is before it happens |

![Jo crossing a bridge](docs/bridge.jpg)
![A keeper at the sea gate](docs/keeper.jpg)

## How it is built

- One page, `index.html`, holds the game: rendering, physics, combat, story and interface.
- `assets/` holds the characters and textures.
- `tools/character-builder/` holds the Python scripts that generate the characters.
- There is no build step.

## Status

Tested in a desktop browser without a graphics card. Speed on other computers and play on phones still need testing.

See [CREDITS.md](CREDITS.md).
