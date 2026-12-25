# PageGlass for Firefox

The PageGlass look for Firefox's own toolbars, in CSS only: no extension, no JavaScript, no change to the Firefox app.
Tested on **Firefox 162 for macOS**. Linux and Windows are handled by the installer but have not been tested.

| Light | Dark |
|---|---|
| ![PageGlass for Firefox, light appearance](../docs/firefox-light.png) | ![PageGlass for Firefox, dark appearance](../docs/firefox-dark.png) |

## What you get

- **A live glass bar.** The toolbars show the page below them, blurred and tinted, and bend its colours towards the lower edge.
- **Circles and capsules.** Buttons are glass circles; visible, enabled neighbours melt into one capsule. Back and Forward always share a capsule, and an unavailable one only dims its arrow. Sidebar, Reload, VPN and the menu button always stand alone.
- **Glass address field and tabs**, with horizontal or vertical tabs. The sidebar becomes an inset glass pane.
- **Tab groups as tinted tiles** instead of solid blobs. An unnamed group shows a dot in its colour.
- **Follows your system:** light and dark, *Reduce motion* and *Reduce transparency*.

## Install

```bash
python3 install.py
```

Then quit Firefox completely (⌘Q on macOS) and open it again. Run the same command to update.

The installer picks the default profile. For another one, copy its *Root Directory* from `about:profiles`:

```bash
python3 install.py --profile "/path/to/profile"
```

On macOS you can use [`Aggiorna-PageGlass.command`](Aggiorna-PageGlass.command) instead (messages in Italian). It does the same, but first saves the files it touches in `pageglass-backups/` inside the profile, and checks the result.

**“Access denied” on macOS?** The terminal app needs permission to read other apps' data: *System Settings → Privacy & Security*.

### What the installer changes

Only the Firefox profile, keeping what is already there:

| File | Change |
|---|---|
| `chrome/pageglass.css` | the theme, replaced at every install |
| `chrome/userChrome.css` | one `@import` line at the top |
| `user.js` | turns on `toolkit.legacyUserProfileCustomizations.stylesheets`, which makes Firefox read `userChrome.css` |

### Uninstall

```bash
python3 install.py uninstall
```

The preference stays if you have other rules in `userChrome.css`. Backups are not deleted.

## Settings

In `about:config`, create these as booleans:

| Preference | Effect |
|---|---|
| `pageglass.live` = `false` | Static glass: same look, but the bar no longer shows the page. |
| `pageglass.disabled` = `true` | Stock Firefox look, without uninstalling. |

**If Firefox feels slow, turn `pageglass.live` off.** The live bar redraws all the time, even on a still page. On the development Mac it kept 60 fps, but Firefox's GPU process used about 15% of a CPU core when idle, against 0% with static glass.

## How it works

1. A layer 2.5 times as tall as the toolbars covers them and the strip of page just below.
2. A `backdrop-filter` with an SVG `feOffset` slides that strip up under the bar. Sizes are fractions of the layer, so it adapts to density, bookmarks bar and menu bar.
3. Nine more offsets sample progressively deeper towards the lower edge, which gives the curved look; blur and tint finish the glass.
4. Firefox does not know that the bar depends on the page below it and would leave it stale while scrolling. An imperceptible opacity animation keeps it redrawing.

Nothing is captured, stored or sent.

## Differences from the Vivaldi version

- The page is composited live, not projected from screenshots.
- The sidebar pane is static: it never shows the page.
- There is no toolbar toggle: use the settings above.

## Limitations

- Troubleshoot Mode ignores themes like this one, so Firefox looks stock there. Restart normally to get PageGlass back.
- It relies on Firefox's internal element names, which are not a public interface: an update can break parts of it.
- The dot for unnamed tab groups appears only with Firefox in English or Italian; other languages get a plain tinted tile.
- Capsules skip at most three hidden buttons in a row.
