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

## How it was made: one human, one model

I directed and Claude Opus 5.6 built. I wrote no code. I gave goals, references and
criticism in plain language, mostly English with some Spanish. The model turned them
into code, tested it and showed me the result. We went through 18 saved versions and
more than 20 rounds of messages in about six hours, breaks included.

### What I gave the model

| My input | What it changed |
| --- | --- |
| **Purpose:** a game that teaches AI risk | Each place and ending stands for a real AI safety idea |
| **References:** screenshots, articles and written briefs on game design and art | A rainy night city, wet reflections, story and pacing |
| **Player's view:** "not clear what should be done" | One written goal at a time, a gold trail and a compass |
| **Missing energy:** "still not enough action" | Combat, dodging, flying and enemies |
| **Taste:** cinematic realism, a warm and natural heroine | Every character and machine rebuilt |
| **Bug reports:** a screenshot and one sentence | Fixes to walls, bridges, the camera, clothes and hands |

### Who did what

| Me | The model |
| --- | --- |
| Chose the purpose, style and priorities | Proposed the plot, setting and rules |
| Played, looked and judged | Wrote the game code and the character tools |
| Rejected what felt wrong | Turned short comments into technical causes |
| Decided when it was good enough | Ran scripted tests of movement, fights and endings |

### What the collaboration showed

- **Short feedback was enough when it was specific.** "Is she missing a hand?" led the
  model to a measuring error that had made the coat too wide.
- **Systems came faster than faces.** A playable game with combat, a story and endings
  took about two and a half hours. Much of the remaining time went on one character's
  face, hair, hands and clothes.
- **The model misjudged its own work.** It described one new smile as warm and real.
  I saw a face that looked sinister. It also missed crossed eyes, a hidden hand and a
  bag floating behind her back.
- **Passing tests was not the same as being right.** The scripted tests covered rules
  and collisions. Nobody had written a test for "does she look human?"
- **I changed my mind too.** I asked for the cartoon version back, then stopped the
  model halfway and kept the realistic one. Saved versions made that safe.
- **Fixing one thing could break another.** Making the eyes almond-shaped first made
  her look stern. Each change needed a fresh look.

### Why this matters for AI safety

The game asks what a system does when nobody is watching. Making it raised a related
question: what does a system miss when it checks its own work? Here the model was
fast, capable and sometimes confidently wrong. It wasn't hiding anything. It just
couldn't see what I could see. Human oversight worked because I looked at the result
itself, not only at the model's report.

This is one project, not a controlled experiment. It shows what happened here, not how
often it would happen.

## How it is built

- One page, `index.html`, holds the game: rendering, physics, combat, story and interface.
- `assets/` holds the characters and textures.
- `tools/character-builder/` holds the Python scripts that generate the characters.
- There is no build step.

## Status

Tested in a desktop browser without a graphics card. Speed on other computers and play on phones still need testing.

See [CREDITS.md](CREDITS.md).
