# Nocturne-kodi

The official home of Nocturne, a dark, streaming-style skin for Kodi 21. Install this repository once, then install Nocturne from **Add-ons → Install from repository → Nocturne Repository**. New versions install automatically whenever Kodi checks for add-on updates.

**Disclaimer:** this repository contains only the Nocturne skin. It doesn't provide any video content or streaming add-ons.

![Nocturne home screen](screenshots/01-home.jpg)

Nocturne gives Kodi the look of a modern streaming app:
- a big artwork billboard with **Play** and **More Info** buttons;
- a top bar with **Home · TV Shows · Movies · My List · Add-ons**;
- rows of trending, popular, Top 10, new and top-rated titles.

Selecting a movie starts it straight away through **your own add-on**. Selecting a show opens a show page with seasons, episodes and a **Play / Continue** button. While you watch, Nocturne shows its own player screen and counts down to the next episode. Nocturne is built on Estuary (Kodi's default skin), so every settings screen and dialog works as normal.

## Requirements

- **Kodi 21 "Omega"** on Windows, macOS, Linux, Android TV / Google TV, Fire TV, NVIDIA Shield or Raspberry Pi.
- **TMDb Helper**. Kodi installs it automatically from the official Kodi repository.
- **Nocturne Helper**, a small background add-on for the next-episode card and other languages. Kodi installs it automatically from the Nocturne Repository.
- At least one video add-on that works as a **TMDb Helper player**.
- For 4K: a 4K TV, a 4K-capable device and roughly 25 Mbit/s or faster internet.

## Install

### On a PC, Mac or phone

1. Download **[repository.nocturne.zip](https://github.com/reecemac17/Nocturne-kodi/raw/main/repository.nocturne.zip)**.
2. In Kodi, open **Settings → System → Add-ons** and turn on **Unknown sources**.
3. Open **Settings → Add-ons → Install from zip file** and choose `repository.nocturne.zip`.
4. Open **Install from repository → Nocturne Repository → Look and feel → Skin → Nocturne → Install**. Answer **Yes** when Kodi asks to switch skin, then **Yes** to keep it.
5. The **Welcome to Nocturne** screen opens. Pick your movie player and your TV player, then press **Done**.

### On a TV, Fire TV or Android box

1. Turn on **Unknown sources** as in step 2 above.
2. Open **Settings → File manager → Add source**. Enter `https://reecemac17.github.io/Nocturne-kodi/` and name it `nocturne`.
3. Open **Settings → Add-ons → Install from zip file → nocturne → repository.nocturne.zip**.
4. Carry on from step 4 above.

## Updates

Nothing to do. Kodi checks the Nocturne Repository when it starts and about once a day. It installs a new version of Nocturne by itself, even while you're using it. To check right away, open **Add-ons → My add-ons → Add-on repository**, highlight **Nocturne Repository**, open the context menu (long-press OK, or **C** / **Menu**) and choose **Check for updates**.

Updates only arrive if **Settings → System → Add-ons → Updates** is set to **Install updates automatically** (Kodi's default).

**Installed Nocturne from a zip before the repository existed?** Kodi only updates an add-on from the repository it was installed from, so move it over once:
1. Install the repository (steps 1–3 above).
2. Switch to Estuary for a moment: **Settings → Interface → Skin → Estuary**.
3. Open **Add-ons → My add-ons → Look and feel → Skin → Nocturne → Versions**, and choose the version marked **Nocturne Repository**.
4. Switch back: **Settings → Interface → Skin → Nocturne**.

From then on Nocturne updates itself.

## One-click playback

Nocturne passes every click to TMDb Helper, which hands the title to the add-on you chose as the **default player**:

| You select… | What happens |
|---|---|
| A movie tile, or **Play** on a movie | It starts playing in your default movie player. |
| A show tile | The show page opens with **Play S1:E1**, or **Continue S2:E5** if you use Trakt. |
| An episode tile | That episode starts playing. |
| **Choose Source** | You pick a different player/add-on for this one title. |

Set or change the defaults from the welcome screen or in **Skin settings → Nocturne → Default player for movies / TV episodes**.

**Your add-on isn't in the player list?** TMDb Helper can only use add-ons that have a *player file*. Many add-ons include one, or explain in their own settings or docs how to add it to TMDb Helper. Player files go in `userdata/addon_data/plugin.video.themoviedb.helper/players/`. Restart Kodi afterwards.

**Prefer a details page before a movie plays?** Turn off **Skin settings → Nocturne → Play movies instantly when selected**.

## While you watch

![Nocturne player screen](screenshots/10-player.jpg)

Press **OK** (or **Menu**) during playback to open the player screen: the show's logo or title, the episode, a progress bar with the time left and when it ends, and these buttons:

| Button | What it does |
|---|---|
| Play / Pause | Pauses or resumes. |
| Back 10 / Forward 10 | Jumps 10 seconds back or forward. |
| Stop | Stops playback. |
| **Next Episode** | Plays the next episode now. Shown for episodes started from Nocturne. |
| **Choose Source** | Picks a different player/add-on for what's playing. |
| Audio · Subtitles | Kodi's audio and subtitle settings: language, delay, download subtitles. |
| Settings | Kodi's other player settings, such as video, bookmarks and playback speed. |

Press **Up** to reach the progress bar, then **Left / Right** to skip back and forward.

### Next episode

![Next-episode card](screenshots/11-next-episode.jpg)

Near the end of an episode, a card shows the next episode and counts down from 30 seconds. When it reaches zero, the next episode plays in your default TV player. Press **Play Now** to start it straight away, or **Watch Credits** to stay with the end of this one. After three episodes in a row have played by themselves, the card asks **Still watching?** and waits for you instead of playing.

The card appears for episodes you start from Nocturne (or from the card itself). At the end of a season it offers the first episode of the next season. There's no card when the next episode hasn't aired yet.

Change it in **Skin settings → Nocturne**:
- **Show the next-episode card:** turn the card off completely.
- **Play the next episode automatically:** off shows the card but never plays by itself.
- **Show the card before the end:** 15, 30, 45, 60 or 90 seconds.

### Paused

![Pause screen](screenshots/12-paused.jpg)

Leave a video paused for 5 seconds and Nocturne shows what you're watching, with the episode summary. It hides as soon as you press a button.

## Other languages

Nocturne's font (Inter) covers English, most European languages, Greek, Cyrillic and Vietnamese. If you set Kodi to a language with another alphabet, such as Arabic, Chinese, Hebrew, Japanese or Korean, Nocturne Helper switches **Settings → Interface → Skin → Fonts** to **Arial based**, a font that can show it. Kodi reloads the skin once when this happens. Switch Kodi back to a language Inter covers and the font switches back too.

Kodi's own Arial font doesn't include Thai, Hindi or Sinhala, so some text in those languages may still show as boxes. Estuary has the same limit.

## Best quality, straight away

A skin can't make a stream 4K. What plays is decided by your add-on, your device and your connection. These settings make the best stream start automatically, with no source list:

1. **In your player add-on's own settings** (the names vary):
   - turn on **Auto-play** (sometimes called "Play first source" or "Skip source select");
   - set **sort by quality** and the **maximum resolution to 4K / 2160p**;
   - turn on **HDR / Dolby Vision** if your TV supports it.
2. **In Kodi:**
   - **Settings → System → Display:** set the resolution to **3840×2160** on a 4K TV.
   - **Settings → Player → Videos:** set **Adjust display refresh rate** to **On start/stop**.
   - **Settings → System → Audio:** turn on passthrough if you use a soundbar or AV receiver.
3. **Your device:** older Fire TV sticks and many TV boxes are limited to 1080p. A 4K stick or box (or an NVIDIA Shield) is needed for 4K.

## Optional extras

- **Continue Watching and Watchlist rows:** sign in to Trakt in **TMDb Helper settings → Trakt**, then turn on **Skin settings → Nocturne → I use Trakt**.
- **My List:** long-press OK (or press **C** / **Menu**) on any title, then choose **Add to favourites**.
- **Accent colour:** **Settings → Interface → Skin → Colours**. Choose from Crimson (default), Ocean, Emerald, Amber or Violet.
- **Hide rows:** turn off **Top 10 rows** or **genre rows** in **Skin settings → Nocturne**.
- **Intro:** when Kodi starts, Nocturne plays a 3-second logo animation, then opens Home. Press any button to skip it, or turn it off with **Skin settings → Nocturne → Play the intro when Kodi starts**. Kodi's own logo still shows first, while Kodi loads.

## Remote control tips

- **Up / Down** moves between rows. The focused row always slides to the top.
- **Back** from any row jumps to the billboard. Press **Back** again to reach the top bar.
- The **search** icon (top right) searches movies and shows. The **gear** opens skin settings, and the **power** icon opens the power menu.

## Troubleshooting

| Problem | Fix |
|---|---|
| "TMDb Helper is needed" message | **Add-ons → Install from repository → Kodi Add-on repository → Video add-ons → TheMovieDb Helper**. |
| Rows stay empty | Check your internet connection, then restart Kodi. TMDb Helper loads its lists from TMDb. |
| Selecting a movie shows a list of players | No default player is set yet. Choose one in **Skin settings → Nocturne**. |
| It plays, but not in 4K | Check the add-on's quality settings and Kodi's display resolution (see above). The source may not exist in 4K. |
| No updates arrive | Check **Settings → System → Add-ons → Updates**. If Nocturne came from an old zip, see [Updates](#updates). |
| No next-episode card | Check **Add-ons → My add-ons → Services → Nocturne Helper** is installed and enabled, and that **Show the next-episode card** is on in **Skin settings → Nocturne**. The card only appears for episodes started from Nocturne, and only when TMDb lists a next episode that has aired. |
| Two next-episode pop-ups | Another add-on (such as Up Next) shows its own. Turn one of them off. |
| The font changed by itself | Your Kodi language uses an alphabet Nocturne's normal font can't show, see [Other languages](#other-languages). To keep the normal font anyway, set **Settings → Interface → Skin → Fonts** back to **Skin default**. Nocturne won't change it again for that language. |
| Want the old look back | **Settings → Interface → Skin → Estuary**. |

## Releasing a new version (maintainers)

Everything Kodi downloads lives in `repo/` and is built by `tools/release.py`. Don't edit `repo/` by hand.

1. Change the skin in `skin.nocturne/`. Some files are generated, so edit their generator instead:
   - the home screen, show page and welcome dialog (`Home.xml`, `Custom_1150_NocturneDetails.xml`, `Custom_1152_NocturneWelcome.xml`): `tools/build_xml.py`;
   - the startup intro (`Startup.xml`, `Custom_1154_NocturneIntro.xml` and `media/nc/intro/`): `tools/make_intro.py` (needs Pillow).
2. Build the release with a higher version number and a changelog line:
   ```
   python3 tools/release.py --bump minor --notes "Added a Kids row"
   ```
   Use `--bump patch` for fixes, `--bump minor` for new features and `--bump major` for big redesigns. Repeat `--notes` for several lines.
3. Commit and push to `main`:
   ```
   git add -A
   git commit -m "Nocturne 1.1.0"
   git push
   ```

Every Kodi with the Nocturne Repository installed picks up the new version within a day, or at its next start. Kodi only updates when the version number goes up, so always use `--bump` for a real release.

To change Nocturne Helper (the next-episode card and font switching), edit `service.nocturne/service.py` and run `python3 tools/release.py --addon service.nocturne --bump patch`. If the skin needs the new version, also raise the `service.nocturne` version in `skin.nocturne/addon.xml` and release the skin.

To change the repository add-on itself (for example its address), edit `repository.nocturne/addon.xml` and run `python3 tools/release.py --addon repository.nocturne --bump patch`.

The player icons in `skin.nocturne/media/nc/osd_*.png` are drawn by `tools/make_icons.py` (needs Pillow).

## What's in this repository

| Path | What it is |
|---|---|
| `skin.nocturne/` | The skin's source. |
| `service.nocturne/` | Nocturne Helper: the background add-on for the next-episode card and font switching. |
| `repository.nocturne/` | The repository add-on that tells Kodi where to find updates. |
| `repo/` | The files Kodi downloads: `addons.xml`, its checksum and the add-on zips. Built by `tools/release.py`. |
| `repository.nocturne.zip` | The repository add-on's zip at a fixed address, for first-time installs. |
| `index.html` | Download page, also readable by Kodi's File manager (served by GitHub Pages). |
| `tools/release.py` | Builds a release. |
| `tools/build_xml.py` | Generates the home screen, show page and welcome dialog XML. |
| `tools/make_icons.py` | Draws the player icons. |
| `tools/make_intro.py` | Draws the startup intro and writes its XML. |
| `screenshots/` | Screenshots taken in Kodi 21. The titles shown are made-up test data. |

## Credits and licences

- **Skin:** based on Estuary by Team Kodi (artwork CC BY-SA 4.0; code GPL-2.0). See `skin.nocturne/LICENSE.txt`.
- **Font:** Inter by Rasmus Andersson (SIL Open Font License 1.1). See `skin.nocturne/fonts/inter_license.txt`.
- **Data:** rows and artwork come from TMDb through TMDb Helper. Nocturne isn't endorsed by or affiliated with TMDb.
