# Transcript Search

## Run on a new PC

Copy the `search` script to any directory. Run it in a Linux or macOS terminal, or inside WSL with Linux tools installed. Transcript search needs Python 3.9+, ripgrep (`rg`) with PCRE2 support, and a recent fzf. You can check your ripgrep build with `rg --pcre2-version`. Playback uses MPV by default.

```sh
python3 /path/to/search \
  --transcripts "$HOME/Documents/Transcripts" \
  --videos "/media/External Drive/Course Videos"
```

### Set your folders once

Create a file named `.env` next to the `search` script. Paste these two lines and replace the paths with your own:

```dotenv
TRANSCRIPT_ROOT=~/Documents/Transcripts
VIDEO_ROOT="/media/External Drive/Course Videos"
```

Run `python3 /path/to/search` from any directory. For Home Manager or a per-user setup, put the file at `~/.config/transcript-search/.env` (under `$XDG_CONFIG_HOME` if set). The application-menu launcher reads it too. The program looks beside the script first and uses the per-user file if there is no file beside the script.

For each folder, the lookup order is command-line flag, environment variable, `.env` setting, then the original default (`~/ics-transcripts` or `~/ics-video-original`). Relative paths in `.env` are relative to the file. Relative paths from flags and environment variables are relative to your working directory. The file accepts leading `~`, optional quotes, and whole-line comments starting with `#`. Write paths directly using `~` or an absolute path. Use the same path for both settings if transcripts sit alongside your videos.

Optionally add `BROWSER_BIN=firefox` or `MPV_BIN=/path/to/mpv` to `.env`. Use an executable name on PATH or a path to the executable. A relative executable path starts with `./` and is resolved from the file. Environment variables override these settings. The Browser option uses Python's default browser selection when `BROWSER_BIN` is unset. Local video playback and timestamp support depend on the browser and desktop.

### Add a Linux application-menu shortcut

After extracting the bundle to its permanent folder, run this once:

```sh
python3 /path/to/search --install-desktop
```

Open **iCS Transcript Search** from your application menu. The shortcut opens the program in a terminal and reads the same `.env`. Run the installer again if you move the script. To remove the shortcut, delete `~/.local/share/applications/ics-transcript-search.desktop` (under `$XDG_DATA_HOME/applications` if set).

### What to copy

- For regex and literal search, copy only the `.txt` transcripts you want to search. You can search and preview them even with the video drive disconnected.
- For timestamp playback, keep each transcript and video at the same relative path under their respective roots. For example, `Course Week 1/lecture.txt` pairs with `Course Week 1/lecture.mp4`. The selected transcript line needs a leading timestamp such as `[00:12:34]` or `[00:12:34.500]`. Video extensions are tried in order `.mp4`, `.mkv`, then `.webm`.
- For title search, keep the titles in the video or transcript filenames. A video with a matching transcript shows one result with a transcript preview.
- For fuzzy concept search, also copy `ledgers/1-atomic/*.json` into the same location under the new transcript root. Each ledger's `source_path` should be relative to that root so the index works after you move it.

Home Manager is optional. To let it manage the dependencies and shortcut, import `transcript-search.nix` and include `search` in the Git flake source. Rebuilding installs `transcript-search` with Python, ripgrep, fzf, and MPV, plus its own desktop entry.

## Search controls

Start the script in a terminal or launch **iCS Transcript Search** from your Home Manager application menu. It starts in live PCRE2 transcript search. `C-t` selects regex mode, `C-l` selects literal text search, and `C-r` selects fuzzy search over indexed concepts. Press `M-t` to search video titles and type a title such as `live clinic 48`. Switching modes retains the query. `RET` opens the selected result in MPV, at the beginning for title results and at the matching timestamp for transcript results. `C-o` offers MPV (selected by default) and the browser. Opening a video keeps the current query, mode, directory scope, and selection. `C-g` or `Esc` exits. Key names use Emacs notation (`C-t` means Ctrl+t, `M-x` means Alt+x, and `M-<` means Alt+<).

`M-x` opens a searchable command palette with command names, descriptions, and bindings. It includes query editing and navigation commands. `C-h` opens a searchable key reference. Auxiliary pickers return to the existing search when dismissed; `RET` runs the selected command in the palette.

`M-s` opens the directory picker. Type a folder name and press `RET` to search the highlighted folder, or mark several folders with `Tab` and press `RET` to search them together. Parent selections include their children. `M-a` restores **All directories**, and `Esc` cancels. The active scope appears beside the search status and applies to every search mode. You can also run `all-directories` through `M-x`.

| Keys | Action |
| --- | --- |
| `C-n` / `C-p` | Next / previous result. |
| `M-<` / `M->` | First / last result. |
| `C-a` / `C-e` | Beginning / end of query. |
| `C-b` / `C-f` | Backward / forward character. |
| `M-b` / `M-f` | Backward / forward word. |
| `C-k` / `C-y` | Kill to end / yank. |
| `C-u` | Kill to beginning. |
| `C-w` / `M-DEL` | Kill preceding word (whitespace-delimited with `C-w`). |
| `M-d` | Kill following word. |
| `M-v` | Toggle transcript preview. |
| `M-p` / `M-n` | Scroll preview by a page. |
| `S-Up` / `S-Down` | Scroll preview by a line. |

Regex and literal matches are highlighted in the result list and full transcript preview. The preview opens around the selected line and can scroll through the rest of the transcript. Search state lasts for the current session; no query history is saved across sessions.

Regex search accepts bare PCRE2 patterns or `/pattern/flags` literals. Bare patterns use smart case (case-insensitive unless they contain uppercase letters) and line anchors. Slash literals are case-sensitive unless `i` is present; `^` and `$` anchor to the file unless `m` is present. Lookarounds, backreferences, named groups, Unicode properties, and inline modifiers are supported. This is PCRE2 syntax, rather than a JavaScript engine.

| Flag | Meaning |
| --- | --- |
| `g` | Accepted; search always returns all matching lines, once per line. |
| `i` | Case-insensitive matching. |
| `m` | `^` and `$` match line boundaries. |
| `s` | Dot also matches newlines. |
| `u` | Accepted; Unicode is always enabled. |
| `x` | Extended mode: ignore unescaped whitespace and allow `#` comments. |

Examples: `/\b(memory|attention)\b/gi`, `/(?<=working )memory/i`, `/\b(\w+)\s+\1\b/gi`, `/^\[00:12:/m`, `/first.*second/gis`. Escape delimiters as `\/`, or put a slash in a character class such as `[/]`. A query starting with `/` is treated as a slash literal; use `[/]path` for a bare pattern starting with a literal slash. Duplicate or unsupported flags and invalid expressions appear in the result header, with no selectable results. No matches has its own status.

Patterns can span lines using `\n`, `\s`, or dot with `s`. Each line covered by a match keeps its original preview and seek location. The browser receives a percent-encoded local file URL with a media fragment. Seeking depends on its media support.

Run regression tests with `python3 -m unittest discover -s tests`.
