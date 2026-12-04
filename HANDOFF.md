# Handoff

What this repository is, how the page is built, what was tried and rejected, and
what is still open. Written 4 December 2026, at the point where work moved from a
Claude Code cloud session to a local one.

This file is in a **public** repository. It covers the repo and the design work
only. Nothing about applications, correspondence, or collaborators belongs here.

---

## 0. State

| | |
|---|---|
| Live | `main` renders at github.com/ridhungujja. The repo name must stay `ridhungujja` exactly, or the profile README stops rendering |
| Workflow | `.github/workflows/refresh.yml`, daily at 07:17 UTC, plus `workflow_dispatch` |
| Last structural change | the terminal-idiom rebuild and the spacing pass |
| Open items | section 6 |

Branch `claude/great-darwin-f47sfv` exists and is level with `main`. Changes have
been going straight to `main` by the owner's instruction, no pull request.

---

## 1. The principle the repo is built on

**No number on the page is typed by hand.** Every figure is generated from a file
that is fetched from the study repository that produced it.

This exists because of a specific failure. The page used to hardcode a private
equity persistence coefficient of 0.214. The study moved to 0.344 two days later
and the page kept reporting 0.214 for almost four months, because nothing
connected the two. If you change a number, change it in the study repo and let
the sync pick it up. If you find yourself editing a figure to say something
different from its source, stop: that is the bug this design exists to prevent.

Both sync scripts exit non-zero when a source file has moved or changed shape.
That is deliberate. A red build is better than a figure quietly reporting last
quarter's estimate.

---

## 2. Files

```
README.md                      the page
HANDOFF.md                     this
assets/sync_results.py         study repos  -> research.json
assets/sync_contributions.py   github api   -> contributions.json
assets/make_assets.py          json         -> the SVGs
assets/preview.py              README.md    -> .preview/, rendered and screenshotted
.github/workflows/refresh.yml  runs all three syncs daily, commits if anything moved
```

### sync_results.py

Pulls two things over raw.githubusercontent:

- `modern-redline/loanlevel_output/table_models.csv` -> the eight-model ladder
- `pe-firm-persistence/RESULTS.md` -> the headline row, parsed with a regex
  against the markdown table

The `RESULTS.md` parse is the fragile one. It matches the row beginning
`| **3. Mature, adjacent only`. If that table is reformatted the script dies
loudly, which is the intended behaviour, but it is the first thing to check when
the workflow goes red.

### sync_contributions.py

GraphQL against the GitHub API, needs `GITHUB_TOKEN`. Returns the contribution
calendar, commit count, public repo count and language bytes.

`EXCLUDE` lists repos to leave out of the language totals: the podium iterations,
which would triple-count the same TypeScript, and this repo under both of its
names. **It matches by literal name on purpose.** The old version excluded the
profile repo by comparing against a `USER` constant, and when the repo was
renamed to `ridhungujjaWAIT` the test silently stopped matching and the generator
started counting its own source code as the owner's Python.

### make_assets.py

Four figures, each drawn light and dark:

- `banner`: name, tagline, school, role
- `ladder`: the eight-model coefficient plot, point estimates and 95% intervals
  as estimated
- `activity`: contribution counter with a weekly sparkline, streaks, language
  byte shares, and the calendar, all in one SVG so the pieces cannot drift apart
- `section(label)`: the lowercase monospace header rules, one per entry in
  `SECTIONS`

### preview.py

```bash
python3 assets/preview.py           # build and serve
python3 assets/preview.py --shot    # also screenshot, light and dark, both widths
```

Renders at 696px and 904px. **Check the 696px one.** That is the profile column
width, and it is where the page actually lives.

---

## 3. Constraints found the hard way

These are all things that cost real time to discover. Read before redesigning.

**A profile README renders in about 700px, not 900.** The avatar sidebar takes
the left of the page. Everything here is drawn at `W = 700` for that reason. The
original build was 880px wide and was being scaled to 79% on the page it was
built for, which is why its captions were illegible and why two 416px cards that
a commit message claimed sat side by side never did.

**GitHub strips `style` and `class` from a README.** A heading cannot be
restyled in markup. That is why the lowercase section rules are drawn as SVG
images rather than written as markdown headings.

**Inline code pills break across lines when they wrap.** A long `` `span` `` that
wraps leaves the grey background split into ragged chunks. Every stat line in the
README is capped at 70 characters so each pill stays on one row. If you add one,
keep the cap.

**Links inside an SVG are inert once GitHub serves it through `<img>`.** If
something needs to be clickable it has to be real markdown around the image, not
an `<a>` inside the SVG.

**`<picture>` is rewritten into GitHub's own `<themed-picture>` element**, which
drops a surrounding `<a>` and stretches the image to the full column. A themed
image cannot also be a link. Use a flat `<img>` when it must be clickable.

**SMIL animation survives GitHub's image proxy; JavaScript and `<iframe>` do
not.** The old page used SMIL for an analog clock and an audio visualiser. Both
worked. Anything script-driven will not.

**SMIL value lists are semicolon separated.** Commas silently invalidate the
whole animation and it renders as a frozen frame with no error.

**Markdown joins consecutive lines into one paragraph.** A title line followed by
a stat line needs an explicit `<br>`, or they run together.

**A date stamp in a generated data file means a commit every day.** The old
`data.json` wrote the current date into itself, so `git add` always found a diff
and `main` collected a bot commit daily whether or not a number had moved. 135 of
the first 151 commits in this repo are that. Neither current data file carries a
timestamp, and neither should.

---

## 4. What was removed, and why

The page used to carry a 48-tile logo wall, contribution and commit stat tiles, a
language composition bar, an analog clock on Wilmington time, two Spotify cards
with a SMIL equaliser, and a Buy Me a Coffee button. A contribution snake
workflow was present but paused.

All of it came out when the page was repointed at an academic audience. The
reasoning, kept because it will come up again:

- **The logo wall.** Listing Git, GitHub, Bash, HTML and CSS as skills reads as
  inexperience to a research reader. The stack is back as one line of plain
  lowercase text instead.
- **Vanity counters.** Contribution and commit counts measure something the
  intended reader does not value. Some of this came back later by request, see
  section 6.
- **The clock, the Spotify cards, the coffee button.** Decoration with no
  informational content, and the burrito button in particular reads badly in an
  academic context.

**The banner scatter was fabricated.** The old `regression_points()` drew 65
gaussian points from a fixed seed and rotated the cloud until its realised OLS
slope hit the published coefficient, under a module docstring claiming every
figure was drawn from real numbers. It is gone, replaced by the coefficient
ladder, which is the committed table. Do not reintroduce anything like it. On a
page whose argument is that the author reports numbers honestly, a synthetic
figure is the one thing that cannot be there.

---

## 5. Where the page's claims come from

Every assertion on the page traces to a file, not to memory:

| Claim | Source |
|---|---|
| 464,579 records, 76,921 applications, 4.26pp | `modern-redline`, `README.md` and `loanlevel_output/table_models.csv` |
| the eight-model ladder | `modern-redline/loanlevel_output/table_models.csv`, via sync |
| hand-written fixed effects and clustered errors | `modern-redline`, project brief, methods section |
| β = 0.344, CI [0.168, 0.521], 220 pairs, 116 families | `pe-firm-persistence/RESULTS.md`, via sync |
| 2,730 chamber-years, 50 states, 1993-2022 | `partisan-divergence/README.md` |
| 300 quotes, 1973-2023, 35 labels, 9 families | the JPE dataset repo |
| contributions, streaks, language bytes | GitHub API, via sync |

If you restate a number in prose, check it against the source first. Two numbers
on the page have been wrong at some point in its history and both times it was
because prose drifted from data.

---

## 6. Open work

1. **The JPE repository is private**, so that link 404s for every visitor. The
   owner sees it resolve because the owner is logged in. Either make it public or
   drop the hyperlink and keep the entry as text.
2. **Pinned repositories.** `modern-redline` and `partisan-divergence` should be
   pinned. This is a GraphQL mutation and cannot be done over REST, so it is a
   manual step on the profile page under "Customize your pins."
3. **The contribution calendar is sparse**, 20 active days out of 369, because
   the work happens in bursts and much of it is in private repos. It was added by
   request. If it ever looks like it is working against the page, the counters
   and the language bar carry the density without the empty grid.
4. **Partisan Divergence is at stage 0.** When it has results, its stat line
   should carry them and it should probably get a figure, the way the HMDA study
   has the ladder. The highest-risk part of that project is whether municipal
   bond pricing data can actually be obtained for free; establish that before
   building anything downstream of it.
5. **The ASCII portrait** behind the `the film` toggle was downsampled from
   247x319 to 59x76 so it fits the column. Source art is not in the repo.
6. **The two script renderings of the name** in the footer were written by a
   model and corrected once by the owner. Treat them as needing a native
   reader's confirmation, not as verified.

---

## 7. Voice

The owner's standing preference, which has been enforced throughout: **zero em
dashes** in anything written for him. Grep for the character U+2014 before handing work over. A
minus sign in a numeric range, U+2212, is a different character and is fine.

Beyond that, what was asked for repeatedly and what kept missing:

- **No prose where a fact will do.** Each project is a title and one or two lines
  of hard numbers. Earlier drafts wrote paragraphs about what the numbers meant
  and were cut twice for it.
- **Nothing that reads as machine-written.** Openers like "I work on empirical
  questions" and summarising lines about what the author has learned were called
  out by name and removed.
- **No jokes that announce themselves.** Labels like "The award in question" were
  rejected as corny. The register that works is flat and underplayed: state the
  thing, do not wink at it.
- The reference the design was tuned against is a terminal-style profile:
  lowercase monospace section rules, dense stat panels, zero explanation.

---

## 8. Running it

```bash
python3 assets/sync_results.py          # needs network
python3 assets/sync_contributions.py    # needs GITHUB_TOKEN or gh auth
python3 assets/make_assets.py           # offline, reads the json
python3 assets/preview.py --shot        # look at it before pushing
```

`make_assets.py` is deterministic. Running it without changing a data file
produces byte-identical SVGs, so a non-empty `git diff` after running it means a
number actually moved.
