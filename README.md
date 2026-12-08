## Ten Finger Typing Trainer


**Quick Start**

Once GitHub Pages is enabled and deployed, open:

https://rmwegat.github.io/TouchTypeTrainer/

- **iPad:** connect your keyboard, open the link in Safari, then choose
  **Share > Add to Home Screen > Add**. Leave **Open as Web App** enabled if
  offered. Launch from the Home Screen, tap the practice text, and start typing.
- **Windows PC:** open the link in Edge or Chrome. Click **Install app**, or use
  the install option in the address bar/browser menu. Launch it afterward from
  Start or your desktop shortcut. No Python, download extraction, or coding
  setup is needed.
- Installation is optional: the same link works in a normal browser tab.
  The in-app **Install app** button also shows manual installation instructions
  when the browser does not offer a direct installation prompt.
- On the first visit, stay online until the app says **Ready for offline use**.
  It can then reopen and run offline, including both lexicons and quote modes.
  Browsers can remove cached data, so reconnect if offline access stops working.
- Settings and scores are local to each device/browser installation, not synced.
  Existing scores from opening the HTML file directly are not automatically
  transferred to the hosted website.

The iPad workflow is designed for an attached physical keyboard, not an
on-screen touch keyboard.

**Publishing the app (maintainer, once)**

1. In this GitHub repository, open **Settings > Pages** and set **Source** to
   **GitHub Actions**.
2. Commit and push the app files and `.github/workflows/pages.yml` to `main`.
3. Wait for **Deploy typing trainer** in **Actions** to finish successfully.
   The deployment's URL is the link to share with users.

The workflow publishes only the public app assets, not Python scripts or your
whole repository. Every push to `main` redeploys and versions the offline cache.
Updates are downloaded when the app is opened online; users choose
**Update app (reload)** when ready, so an update does not interrupt a round.
After rebuilding lexicons, commit the generated browser bundle as well.

For local development, opening `index.html` still supports practice, but
installation/offline caching requires HTTPS (or localhost during development):

```powershell
python -m http.server 8000 --bind 127.0.0.1
```

Open http://localhost:8000. If hosting somewhere other than GitHub Pages, change
`CACHE_VERSION` in `sw.js` whenever cached app assets change. All app URLs are
relative, so hosting under a repository subdirectory is supported. No external
font service or runtime CDN is needed.


**About**

This project was created to have a ten finger typing trainer that fits my exact needs.

Feel free to use this code yourself and make your own modifications.

**Practice**

- Expand **Practice settings** to choose language, keyboard layout, mode, and
  pace together. Collapse it again to leave more room for the practice text.
- Choose English, German, Java, Python, C, C++, or Shell and QWERTY or QWERTZ
  independently. Coding languages use keywords, built-in types/commands, and
  short syntax tokens, not full programs. Each token has matching brackets.
  Quotes are available only for English/German; choosing a coding language
  while in Quotes mode switches to Endless.
- Modes: endless practice; timed rounds (30, 60, 120 seconds or a custom
  positive whole number); word rounds (30, 60, 100 words or a custom positive
  whole number); and original English/German practice quotes.
- Quotes mode includes 30 original passages per language, from short exercises
  to longer paragraphs with varied punctuation. Each language has its own
  shuffled rotation: all passages are offered before any repeat, including no
  immediate repeat between rotations. Rotations restart when you reload.
  Changing the keyboard layout or pace while ready keeps the current quote.
  Preparing the next round selects a fresh one.
- Type to start, or click Start. Press Enter or Stop to finish early.
  Word and quote rounds finish on the final character, without a trailing space.
- After finishing, the score stays paused. The next typing key only prepares
  fresh text; the following typing key starts the next round. Held keys do not
  skip this pause. Settings and buttons can be used without typing into a round.
- WPM is correct characters divided by five, per minute. Accuracy uses the
  final corrected text. Every nonempty round, including an early finish, saves
  its WPM. The displayed average is the arithmetic mean of those round scores.
  Reset average WPM clears the saved scores, not your settings.
- The word counter beside the timer counts fully entered words/tokens,
  including ones containing mistakes. Backspacing updates it. Word and quote
  rounds also show the target count.
- The orange pace cursor moves at five characters per WPM per minute,
  independently of your typing. It defaults to your saved average (inactive
  until the first score), or you can set a custom positive whole-number WPM.
  Pace is fixed for the duration of a round; disable the checkbox to hide it.
- Settings, custom values, and WPM history are saved locally in your browser
  and restored when reopening. Keep using the same browser and file location
  (or web origin); private browsing, clearing site data, or blocked storage can
  prevent persistence. Storage failures are shown in the app.

The quote library lives in [resources/quotes.js](resources/quotes.js). Add or
edit original practice passages in its `en` and `de` arrays; keep each passage
unique within its language. No lexicon regeneration is needed. The library
also works from disk and is included in the offline app.

**Lexicon management**

The app loads the checked-in `resources/lexicons.js` bundle directly, including
when opening `index.html` from disk. No server, fetch requests, Python runtime,
or manual copying into `script.js` is needed to use the trainer.

To regenerate the lexicons (PowerShell, from the repository directory):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lexicons.txt
.\.venv\Scripts\python.exe generate_lexicons.py
```

By default this writes both languages to `resources` relative to the generator,
not the current working directory:

- `lexicon_english.json` and `lexikon_deutsch.json`: JSON arrays.
- `lexicon_english.txt` and `lexikon_deutsch.txt`: one word per line.
- `lexicons.js`: generated browser bundle containing the same lists.

Generation preserves frequency order, removes duplicates, normalizes Unicode,
and accepts only words of at least three letters from the language's alphabet.
Each alphabet letter must appear in at least one word; rare letters must appear
in at least three distinct words. Coverage replacements preserve previous
coverage and the exact requested word count. Generation is deterministic for
the same source data and options; random selection happens in the trainer.
`wordfreq` folds German `ß` into `ss`, so three explicit spellings (`straße`,
`groß`, `heißen`) supplement its coverage pool.

Options:

```powershell
.\.venv\Scripts\python.exe generate_lexicons.py --en-count 5000 --de-count 5000
.\.venv\Scripts\python.exe generate_lexicons.py --format json --output-dir exports
.\.venv\Scripts\python.exe generate_lexicons.py --help
```

Formats are `all` (default), `json`, `txt`, and `js`. Counts must be positive;
if a filtered pool is too small or coverage is impossible, generation fails
explicitly. Increase `--pool-multiplier` (default 5) for a larger source pool.
Both languages are validated before any output is written.

To customize the lists, edit the language JSON files in `resources`, keeping
the desired number of valid, unique words and sufficient letter coverage. Then
rebuild only the bundle, offline and without installing `wordfreq`:

```powershell
python generate_lexicons.py --source-dir resources --format js
```

Use matching `--en-count` and `--de-count` values if your lists are not 10,000
words long. `--source-dir` expects the JSON filenames listed above. Invalid
words are filtered; insufficient counts or coverage are reported, not silently
ignored. A fresh generation without `--source-dir` replaces local edits.
Reload the app after rebuilding the bundle.

Run the dependency-free generator tests with:

```powershell
python -m unittest -v test_generate_lexicons
```

**DISCLAIMER**

The lexicons are based on common English and German words, with small additions
for letter coverage, and may contain inappropriate language.
