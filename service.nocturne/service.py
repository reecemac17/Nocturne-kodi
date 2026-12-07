# Nocturne Helper: the next-episode card, player buttons and font fallback for the Nocturne skin.
#
# How it fits together:
# - Before every TMDb Helper play, Nocturne sets Window(Home).Property(nc.ctx) to
#   "tv|<tmdb_id>|<season>|<episode>" or "movie|<tmdb_id>||".
# - When the video starts, this service takes that context, looks up the next episode through
#   TMDb Helper and publishes it as Window(Home).Property(nc.next.*) for the player overlay.
# - Near the end of the episode it opens script-nocturne-nextepisode.xml (part of the skin),
#   counts down and plays the next episode through TMDb Helper, with the user's default player.
# - The player overlay asks for actions through Window(Home).Property(nc.cmd).
import json
import threading
import time

import xbmc
import xbmcaddon
import xbmcgui

try:
    import unicodedata
except ImportError:  # some minimal Python builds
    unicodedata = None

ADDON = xbmcaddon.Addon()
SKIN = 'skin.nocturne'
TMDBH = 'plugin.video.themoviedb.helper'
HOME = xbmcgui.Window(10000)
DIALOG_XML = 'script-nocturne-nextepisode.xml'

STILL_WATCHING_AFTER = 3   # episodes played back to back without a button press
CONTEXT_MAX_AGE = 300      # seconds a play request may take to start
MIN_LENGTH = 60            # ignore clips shorter than this
AUTOPLAY_LEAD = 3.0        # start the next episode this many seconds before the end: closer to the
                           # end, Kodi's own end-of-video handling can cancel the new video
DEFAULT_SECS = 30
SECS_CHOICES = (15, 30, 45, 60, 90)
NEXT_KEYS = ('available', 'title', 'label', 'thumb', 'plot', 'showtitle', 'countdown', 'heading',
             'btn1', 'btn2', 'autoplay', 'mode')
CUR_KEYS = ('type', 'tmdb_id', 'season', 'episode')

ACTION_PREVIOUS_MENU = 10
ACTION_NAV_BACK = 92
BTN_PLAY = 3001
BTN_DISMISS = 3002
PROGRESS = 3010


def log(msg, level=xbmc.LOGINFO):
    xbmc.log(f'[service.nocturne] {msg}', level)


def rpc(method, **params):
    req = {'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}
    try:
        return json.loads(xbmc.executeJSONRPC(json.dumps(req))).get('result')
    except (ValueError, TypeError) as exc:
        log(f'{method} failed: {exc}', xbmc.LOGWARNING)
        return None


def to_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def skin_active():
    return xbmc.getSkinDir() == SKIN


def skin_setting(name):
    return xbmc.getCondVisibility(f'Skin.HasSetting({name})')


def countdown_secs():
    secs = to_int(xbmc.getInfoLabel('Skin.String(nc.upnext_secs)'), DEFAULT_SECS)
    return secs if secs > 0 else DEFAULT_SECS


def play_tmdb(ctx, choose=False):
    args = [f'play={ctx["type"]}', f'tmdb_id={ctx["tmdb_id"]}']
    if ctx['type'] == 'tv':
        args += [f'season={ctx["season"]}', f'episode={ctx["episode"]}']
    if choose:
        args.append('ignore_default=true')
    xbmc.executebuiltin(f'RunScript({TMDBH},{",".join(args)})')


class NextDialog(xbmcgui.WindowXMLDialog):
    """The next-episode card. Its layout lives in the skin; labels come from Home properties."""

    def onInit(self):
        self.helper.dialog_ready = True
        try:
            self.setFocusId(BTN_PLAY)
        except RuntimeError:
            pass

    def set_progress(self, percent):
        try:
            self.getControl(PROGRESS).setPercent(max(0.0, min(100.0, percent)))
        except (RuntimeError, TypeError):
            pass

    def onClick(self, control_id):
        if control_id == BTN_PLAY:
            self.helper.play_next(auto=False)
        elif control_id == BTN_DISMISS:
            self.helper.dismiss()

    def onAction(self, action):
        if action.getId() in (ACTION_PREVIOUS_MENU, ACTION_NAV_BACK):
            self.helper.dismiss()


class Player(xbmc.Player):
    def __init__(self, helper):
        super().__init__()
        self.helper = helper

    def onAVStarted(self):
        self.helper.on_started()

    def onPlayBackEnded(self):
        self.helper.on_finished(ended=True)

    def onPlayBackStopped(self):
        self.helper.on_finished(ended=False)

    def onPlayBackError(self):
        self.helper.on_finished(ended=False)


class Helper:
    def __init__(self):
        self.monitor = xbmc.Monitor()
        self.player = Player(self)
        self.pending = None      # what Nocturne asked TMDb Helper to play
        self.current = None      # what is playing now (if Nocturne started it)
        self.next = None         # the episode after it
        self.lookup_id = 0
        self.dialog = None
        self.dialog_ready = False
        self.dismissed = False
        self.autoplay_done = False
        self.last_font_check = 0
        self.font_lang = None

    # ---- context from the skin -------------------------------------------------------------

    def read_context(self):
        raw = HOME.getProperty('nc.ctx')
        if not raw:
            return
        HOME.clearProperty('nc.ctx')
        parts = (raw.split('|') + ['', '', '', ''])[:4]
        kind, tmdb_id = parts[0], parts[1]
        if kind not in ('tv', 'movie') or not tmdb_id.isdigit():
            log(f'ignoring context {raw!r}', xbmc.LOGDEBUG)
            return
        ctx = {'type': kind, 'tmdb_id': tmdb_id, 'season': to_int(parts[2], 1), 'episode': to_int(parts[3], 1),
               'time': time.time(), 'streak': 0}
        self.pending = ctx

    def read_command(self):
        cmd = HOME.getProperty('nc.cmd')
        if not cmd:
            return
        HOME.clearProperty('nc.cmd')
        log(f'command {cmd}')
        if cmd == 'playnext':
            self.play_next(auto=False)
        elif cmd == 'choosesource' and self.current:
            self.close_dialog()
            ctx = dict(self.current, time=time.time())
            self.pending = ctx
            play_tmdb(ctx, choose=True)
        elif cmd == 'upnext_time':
            self.choose_time()

    def choose_time(self):
        current = countdown_secs()
        labels = [f'{s} seconds before the end' for s in SECS_CHOICES]
        pre = SECS_CHOICES.index(current) if current in SECS_CHOICES else -1
        idx = xbmcgui.Dialog().select('Show the next-episode card', labels, preselect=pre)
        if idx >= 0:
            xbmc.executebuiltin(f'Skin.SetString(nc.upnext_secs,{SECS_CHOICES[idx]})')

    # ---- playback --------------------------------------------------------------------------

    def matches_player(self, ctx):
        """False if the video that started is clearly not the one Nocturne asked for."""
        if ctx['type'] != 'tv':
            return True
        season = xbmc.getInfoLabel('VideoPlayer.Season')
        episode = xbmc.getInfoLabel('VideoPlayer.Episode')
        if season.isdigit() and episode.isdigit():
            return int(season) == ctx['season'] and int(episode) == ctx['episode']
        return True

    def on_started(self):
        self.read_context()
        self.close_dialog()
        self.clear_next()
        self.dismissed = False
        self.autoplay_done = False
        ctx, self.pending = self.pending, None
        if not ctx or time.time() - ctx['time'] > CONTEXT_MAX_AGE or not self.player.isPlayingVideo() \
                or not self.matches_player(ctx):
            self.current = None
            self.clear_current()
            return
        self.current = ctx
        for key in CUR_KEYS:
            HOME.setProperty(f'nc.cur.{key}', str(ctx[key]) if ctx['type'] == 'tv' or key in ('type', 'tmdb_id') else '')
        log(f'playing {ctx["type"]} {ctx["tmdb_id"]} S{ctx["season"]}E{ctx["episode"]} (streak {ctx["streak"]})')
        if ctx['type'] == 'tv':
            self.lookup_id += 1
            threading.Thread(target=self.find_next, args=(dict(ctx), self.lookup_id), daemon=True).start()

    def on_finished(self, ended):
        if ended and self.card_should_autoplay():
            self.close_dialog()
            self.play_next(auto=True)
            return
        self.close_dialog()
        if self.player.isPlaying():
            return  # something else already started
        self.current = None
        self.clear_current()
        self.clear_next()

    def clear_current(self):
        for key in CUR_KEYS:
            HOME.clearProperty(f'nc.cur.{key}')

    def clear_next(self):
        self.next = None
        for key in NEXT_KEYS:
            HOME.clearProperty(f'nc.next.{key}')

    # ---- finding the next episode ----------------------------------------------------------

    def episodes(self, tmdb_id, season):
        path = (f'plugin://{TMDBH}/?info=episodes&tmdb_type=tv&tmdb_id={tmdb_id}&season={season}'
                '&nextpage=false&widget=true')
        res = rpc('Files.GetDirectory', directory=path, media='video',
                  properties=['title', 'season', 'episode', 'firstaired', 'premiered', 'art', 'plot', 'showtitle'])
        items = (res or {}).get('files') or []
        return sorted((i for i in items if to_int(i.get('season'), -1) == season and to_int(i.get('episode')) > 0),
                      key=lambda i: to_int(i.get('episode')))

    def find_next(self, ctx, lookup_id):
        try:
            nxt = None
            later = [i for i in self.episodes(ctx['tmdb_id'], ctx['season']) if to_int(i.get('episode')) > ctx['episode']]
            if later:
                nxt = later[0]
            else:
                following = self.episodes(ctx['tmdb_id'], ctx['season'] + 1)
                nxt = following[0] if following else None
            if nxt:
                aired = nxt.get('firstaired') or nxt.get('premiered') or ''
                if aired[:10] > time.strftime('%Y-%m-%d'):
                    log(f'next episode airs {aired[:10]}, not offering it')
                    nxt = None
        except Exception as exc:  # TMDb Helper missing or offline: no card
            log(f'next episode lookup failed: {exc}', xbmc.LOGWARNING)
            nxt = None
        if lookup_id != self.lookup_id or not self.current:
            return
        if not nxt:
            log('no next episode')
            return
        season, episode = to_int(nxt.get('season')), to_int(nxt.get('episode'))
        art = nxt.get('art') or {}
        self.next = {'type': 'tv', 'tmdb_id': ctx['tmdb_id'], 'season': season, 'episode': episode}
        title = nxt.get('title') or nxt.get('label') or f'Episode {episode}'
        HOME.setProperty('nc.next.title', title)
        HOME.setProperty('nc.next.label', f'S{season}:E{episode}')
        HOME.setProperty('nc.next.thumb', art.get('thumb') or art.get('fanart') or art.get('tvshow.fanart') or '')
        HOME.setProperty('nc.next.plot', nxt.get('plot') or '')
        HOME.setProperty('nc.next.showtitle', nxt.get('showtitle') or xbmc.getInfoLabel('VideoPlayer.TVShowTitle'))
        HOME.setProperty('nc.next.available', 'true')
        log(f'next episode is S{season}E{episode} {title}')

    def play_next(self, auto):
        if not self.next:
            return
        streak = (self.current or {}).get('streak', 0) + 1 if auto else 0
        ctx = dict(self.next, time=time.time(), streak=streak)
        self.autoplay_done = True
        self.close_dialog()
        self.pending = ctx
        log(f'playing next episode S{ctx["season"]}E{ctx["episode"]} ({"auto" if auto else "button"})')
        play_tmdb(ctx)

    # ---- the card --------------------------------------------------------------------------

    def still_watching(self):
        return (self.current or {}).get('streak', 0) >= STILL_WATCHING_AFTER

    def autoplay_enabled(self):
        return not skin_setting('nc.upnext_noautoplay') and not self.still_watching()

    def card_should_autoplay(self):
        return (self.next is not None and not self.dismissed and not self.autoplay_done and self.dialog is not None
                and self.autoplay_enabled())

    def dismiss(self):
        self.dismissed = True
        self.close_dialog()

    def close_dialog(self):
        if self.dialog is not None:
            dialog, self.dialog = self.dialog, None
            try:
                dialog.close()
            except RuntimeError:
                pass
            del dialog
        self.dialog_ready = False

    def update_card(self):
        if not self.next or skin_setting('nc.upnext_off') or not skin_active():
            self.close_dialog()
            return
        try:
            total = self.player.getTotalTime()
            elapsed = self.player.getTime()
        except RuntimeError:
            return
        if total < MIN_LENGTH:
            return
        until = total - elapsed - AUTOPLAY_LEAD  # seconds until the next episode starts
        secs = countdown_secs()
        if until > secs + 10:
            self.dismissed = False
            self.autoplay_done = False
        if until > secs + 0.5 or self.dismissed:
            self.close_dialog()
            return
        still = self.still_watching()
        autoplay = self.autoplay_enabled()
        left = max(0, int(until + 0.99))
        if still:
            heading, btn1, btn2 = 'Still watching?', 'Continue', 'Not Now'
        elif autoplay:
            heading, btn1, btn2 = f'Next episode in {left}s', 'Play Now', 'Watch Credits'
        else:
            heading, btn1, btn2 = 'Next episode', 'Play Now', 'Not Now'
        HOME.setProperty('nc.next.mode', 'still' if still else 'next')
        HOME.setProperty('nc.next.autoplay', 'true' if autoplay else '')
        HOME.setProperty('nc.next.countdown', str(left))
        HOME.setProperty('nc.next.heading', heading)
        HOME.setProperty('nc.next.btn1', btn1)
        HOME.setProperty('nc.next.btn2', btn2)
        if self.dialog is None:
            try:
                self.dialog = NextDialog(DIALOG_XML, ADDON.getAddonInfo('path'), 'default', '1080i')
                self.dialog.helper = self
                self.dialog.show()
            except RuntimeError as exc:
                log(f'cannot open the next-episode card: {exc}', xbmc.LOGWARNING)
                self.dialog = None
                self.dismissed = True
                return
        self.dialog.set_progress(100.0 * until / secs if autoplay else 100.0)
        if autoplay and until <= 0 and not self.autoplay_done:
            self.play_next(auto=True)

    # ---- font fallback ---------------------------------------------------------------------

    @staticmethod
    def needs_wide_font():
        """True if Kodi's language uses letters that Inter (Latin, Greek, Cyrillic) can't draw."""
        sample = ''.join(xbmc.getLocalizedString(i) for i in (3, 5, 342, 20343, 24001, 1036, 13012, 10004))
        for ch in sample:
            if ch.isascii() or not ch.isalpha():
                continue
            if unicodedata is not None:
                if unicodedata.name(ch, 'LATIN').split(' ')[0] not in ('LATIN', 'GREEK', 'CYRILLIC'):
                    return True
            elif ord(ch) > 0x052F and not 0x1E00 <= ord(ch) <= 0x1FFF:
                return True
        return False

    def check_font(self):
        if not skin_active():
            return
        lang = xbmc.getLanguage(xbmc.ENGLISH_NAME)
        if lang == self.font_lang:
            return
        self.font_lang = lang
        font = (rpc('Settings.GetSettingValue', setting='lookandfeel.font') or {}).get('value')
        switched_for = xbmc.getInfoLabel('Skin.String(nc.autofont)')
        if self.needs_wide_font():
            # Switch once per language, so a later manual choice of font is kept.
            if font == 'Default' and switched_for != lang:
                log(f'{lang} needs a wider font: switching Nocturne to the Arial fontset')
                xbmc.executebuiltin(f'Skin.SetString(nc.autofont,{lang})', True)
                rpc('Settings.SetSettingValue', setting='lookandfeel.font', value='Arial')
        elif font == 'Arial' and switched_for:
            log(f'{lang} fits the default font: switching back')
            xbmc.executebuiltin('Skin.Reset(nc.autofont)', True)
            rpc('Settings.SetSettingValue', setting='lookandfeel.font', value='Default')

    # ---- main loop -------------------------------------------------------------------------

    def run(self):
        log(f'started (version {ADDON.getAddonInfo("version")})')
        while not self.monitor.abortRequested():
            self.read_context()
            self.read_command()
            if self.current and self.player.isPlayingVideo():
                self.update_card()
            elif self.dialog is not None:
                self.close_dialog()
            now = time.time()
            if now - self.last_font_check > 5:
                self.last_font_check = now
                self.check_font()
            if self.monitor.waitForAbort(0.5):
                break
        self.close_dialog()
        log('stopped')


if __name__ == '__main__':
    Helper().run()
