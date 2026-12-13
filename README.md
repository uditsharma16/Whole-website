# TSO Central Archives

A Sith-themed archive laid over the Order's Google Site, read live and served as a
Cloudflare Worker with static assets. The Google Site is the source of truth: its pages become
vaults, and every Google Doc, Sheet, Slides deck, Form, Drive file or folder those pages link to
or embed becomes a page of the archive. Publishing a change on Google Sites shows up here within
a couple of minutes.

Source site: https://sites.google.com/view/tso-central-archives/home

## What becomes what

| On the Google Site | In the archive |
| --- | --- |
| A tab in the site's menu | A section (I, II, III…) in the index rail and the orrery |
| A page in a tab's dropdown | An inner vault (II.1, II.2…) inside its section |
| A page only linked from other pages | A vault under the page its address sits beneath |
| A menu link that leaves the site | The same link, in the same place in the rail |
| A linked or embedded Google Doc | The document itself, in Google's own viewer, at `/doc/<id>` (and in the archive's search) |
| A Google Sheet | The sheet itself, in Google's own viewer, at `/sheet/<id>` |
| Slides, Forms, Drive files and folders | A framed viewer at `/slides/…`, `/form/…`, `/file/…`, `/folder/…` |
| Every linked file | The Catalogue (A–Z card index) at `/codex` |

Links between pages and documents are rewritten to the archive's own routes, so the whole site,
documents included, reads as one place.

The **Path Picker** at `/paths` (under Records in the rail, and in the archive's search) is
written for the archive rather than read from the Google Site. It asks seven questions and gives
each visitor a main sphere, which means joining both its pathway and its division, and a side
sphere, with a live match board as they answer. The questions, the pathway and division
descriptions, and the trait weights are in the Path Picker block of `src/client/app.js`. Update
them there if the Order's pathways change.

The **New Player Guide** (titled Guide to the Order) at `/guide` is at the top of the rail and
linked from the gate. It walks new players through the Order in nine chapters, each ending with
a plain "Your next step":
1. Joining
2. The low ranks
3. The three doors to Acolyte
4. The Apprentice and the Warrior Trial
5. The Warrior and Sith Reputation
6. Pathways and spheres
7. Overseers and the Lesser Councils
8. The Dark Council and the Powerbase
9. Where to go next

Readers can pick their rank to jump to their next step and tick off requirements as they go.
The ticks, their rank and their place are remembered in their browser. Each chapter can be
linked directly, for example `/guide#warrior`. Its wording is taken from the Order's Google Site
pages and lives in the Guide block of `src/client/app.js`. Update it there when those pages change.

The **Bot Guide** at `/bot` (under Records in the rail, and in search; `/sr-bot` still works)
documents the Order's two Discord bots, each command grouped by what it's for. The **SR Bot**
part covers trainings, Sith Reputation, boosts, apprentices and arrests. It has an at-a-glance
table, a card per command (who, where, options, notes), the role groups and troubleshooting.
It comes from the SR Bot User Guide (November 2026), without the Training of Knowledge commands.
The **KoolBot** part comes from the KoolBot Command Guide (7 November 2026). It covers getting
started, its commands with examples, the owner-only commands, and limits and troubleshooting.
A filter narrows the commands across both bots as you type. The content lives in the Bot Guide
block of `src/client/app.js`; update it there when a bot changes.

Documents must be shared as **Anyone with the link can view** (or published to the web). A
document that isn't is shown as a sealed record with a link to the original.

## Local development

```bash
npm install
npm run dev
```

To develop without reaching Google (or against saved copies of the site and its documents),
point the Worker at any server that mirrors Google's paths as `/<host><path>`:

```bash
npx wrangler dev --var GOOGLE_UPSTREAM:http://127.0.0.1:8899
```

With that set, `https://sites.google.com/view/…` is read from
`http://127.0.0.1:8899/sites.google.com/view/…`, and so on for `docs.google.com` and
`drive.google.com`.

## Deployment

```bash
npm run deploy
```

Pushes to `main` deploy automatically through `.github/workflows/deploy.yml`, which needs the
`CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` repository secrets.

## Effects

Records are kept as holocrons; opening one unlocks it, projects the record's name as a
hologram and splits the screen open onto it. A page that is a roll of the fallen (a portrait, a name and a few lines, again and again,
like the Valley of the Dark Lords) becomes a walk down a canyon past their statues, each
waking from stone as you draw level with it.

Hold the pointer down on any empty part of the page to channel Force lightning, touch the
archive core on the home page, or type `power`. Type `peaceisalie` (the start of the Sith
Code, as one word) or enter it in the terminal to hear the rest of it; the archive stays
awakened for the visit. Type `emperor` (or pick "Summon the Emperor" in the terminal) and
Darth Azazel, the Sith Emperor, rises and powers up. Type `dbz` (or search "kamehameha") and he
charges a Dragon Ball Z style Kamehameha: KA… ME… HA… ME… HA! and a blast that floods the screen. Type `regent` and Darth Zephros, Dark
Regent of the Sith, sheathes his sword as the enemies of the Sith fall. Type `voice` and
Darth Soteris, the Emperor's Voice, wakes an ancient Sith temple and the Emperor's spirit
rises behind him. Type `dhg` and the Dark Honor Guard holds the Emperor's
gate.
Type `wrath` and Darth Astarion, the Emperor's Wrath, burns the enemy's
banners and plants the Sith's in their place while a war map of the galaxy falls world by world. Type `hand` and
Darth Maleagant, the Emperor's Hand, steps out of the shadows and snaps. Type `shield` and Darth
Rex'Aegis, the Shield of the Emperor, drops before the throne. His blue knight's shield breaks a barrage and a
great beam, then bursts outward, and the Dark Honor Guard ignite around him. Everyone starts on full effects; devices that
render the atmosphere slowly switch to a lighter mode automatically, and the footer switch
(or `?fx=lite` / `?fx=full`) chooses either one by hand.

### The Christmas theme (seasonal, on by default)

Until `CHRISTMAS.until` (7 January 2027) the archive is dressed for Christmas. Everyone starts with it on;
the **Christmas** switch in the rail (or the link on the greeting card) goes back to the classic archive,
and that choice is remembered per visitor:
- **Greeting.** Each visit opens with a card: Merry Christmas from the Powerbase and the Dark Honor Guard.
- **Colours and effects.** A winter night behind the crimson, with pine-green and gold accents. The embers fall as snow and Force lightning crackles frost-blue.
- **Background layer.** Strings of twinkling lights, a Sith Christmas tree crowned with the Order's hexagon, drifting snow crystals and snowdrifts.
- **The rites.** Every summoned Sith wears a Santa hat, and Darth Azazel comes as Santa (hat, beard, fur collar and belt), in his own rite, the Kamehameha and on the throne behind the Shield. The art is in the `*-xmas.webp` copies; a few rite lines change too (`data-xmas` in `index.html`).
- **The droid.** It wears a Santa hat.
- **The gifts.** Pressing the gifts at the foot of the stage bursts them open.

Lite mode and reduced motion hold the scene still. The `<head>` script in `index.html` carries the same end
date so the theme applies before the first paint. Keep both dates in step, or set
`CHRISTMAS.enabled = false` to retire the theme early.

### The Halloween hunt (switched off)

The hunt has ended and `HUNT.on` is `false`. When it is `true` in `src/client/app.js`, the Regent answers to `sentinel`, the Voice to
`knowledge` and the Wrath to `rage`, and the droid gives riddles for all eight secrets instead of its usual hints: one each
time it is tapped and now and then on its own. It remembers which secrets this browser has found
and keeps count. With it off, the summons answer to `regent`, `voice` and `wrath` and the droid gives its plain hints.

### The Halloween theme (seasonal)

Until `HALLOWEEN.until` (2 November 2026) visitors can switch on a Nightsister Halloween theme
from the rail. It is off by default and remembered per visitor:
- **Colours.** The crimson turns green with pumpkin-orange accents, and the default holocrons glow green.
- **Effects.** The embers become green spirit-fire, Force lightning crackles green, and the sky flashes green.
- **Background layer.** A sickly moon, a cobweb with a spider, bats, hooded Sith spectres, green fog, blinking eyes and a graveyard of Sith tombstones (one of them the Jedi's).
- **The droid.** It wears a witch's hat.
- **The pumpkin patch.** Pressing the jack-o'-lanterns at the foot of the stage releases a swarm of bats.

Lite mode and
reduced motion hold the scene still. The `<head>` script in `index.html` carries the same end date
so the theme applies before the first paint. Keep both dates in step, or set
`HALLOWEEN.enabled = false` to retire the theme early.
