#!/usr/bin/env python3
"""Generates Nocturne's home screen, details page and welcome dialog.

Run:  python3 tools/build_xml.py skin.nocturne
Rows, tabs and genres are defined in the tables below; edit them and re-run.
"""
import os
import re
import sys

SKIN = sys.argv[1] if len(sys.argv) > 1 else 'skin.nocturne'
XML = os.path.join(SKIN, 'xml')

TMDBH = 'plugin.video.themoviedb.helper'
P = f'plugin://{TMDBH}/?info='
WIDGET = '&amp;nextpage=false&amp;widget=true'
TAB = 'Window(Home).Property(nc.tab)'


def tmdb(info, ttype, extra=''):
    return f'{P}{info}&amp;tmdb_type={ttype}{extra}{WIDGET}'


def genre(ttype, gid):
    return tmdb('discover', ttype, f'&amp;with_genres={gid}&amp;with_id=True')


TRAKT = 'Skin.HasSetting(nc.trakt)'
TOP10 = '!Skin.HasSetting(nc.hide_top10)'
GENRES = '!Skin.HasSetting(nc.hide_genres)'
QUERY = '$INFO[Skin.String(nc.search)]'

# (id, label, path, style, click, extra visible condition)
#   style: landscape | top10 | poster | icon
#   click: tmdb (route through TMDb Helper players) | default (Kodi's own action)
ROWS = {
    'home': [
        (6102, 'Continue Watching', tmdb('trakt_nextepisodes', 'tv'), 'landscape', 'tmdb', TRAKT),
        (6101, 'Trending Movies', tmdb('trending_week', 'movie'), 'landscape', 'tmdb', ''),
        (6103, 'Top 10 Movies Today', tmdb('trending_day', 'movie'), 'top10', 'tmdb', TOP10),
        (6104, 'Popular TV Shows', tmdb('popular', 'tv'), 'landscape', 'tmdb', ''),
        (6105, 'Trending TV This Week', tmdb('trending_week', 'tv'), 'landscape', 'tmdb', ''),
        (6106, 'Top 10 TV Shows Today', tmdb('trending_day', 'tv'), 'top10', 'tmdb', TOP10),
        (6107, 'Popular Movies', tmdb('popular', 'movie'), 'landscape', 'tmdb', ''),
        (6108, 'New Episodes This Week', tmdb('on_the_air', 'tv'), 'landscape', 'tmdb', ''),
        (6109, 'In Cinemas Now', tmdb('now_playing', 'movie'), 'landscape', 'tmdb', ''),
        (6110, 'Critically Acclaimed Films', tmdb('top_rated', 'movie'), 'landscape', 'tmdb', ''),
        (6111, 'Critically Acclaimed TV', tmdb('top_rated', 'tv'), 'landscape', 'tmdb', ''),
        (6112, 'Coming Soon', tmdb('upcoming', 'movie'), 'landscape', 'tmdb', ''),
    ],
    'tv': [
        (6202, 'Continue Watching', tmdb('trakt_nextepisodes', 'tv'), 'landscape', 'tmdb', TRAKT),
        (6201, 'Trending TV Shows', tmdb('trending_week', 'tv'), 'landscape', 'tmdb', ''),
        (6203, 'Top 10 TV Shows Today', tmdb('trending_day', 'tv'), 'top10', 'tmdb', TOP10),
        (6204, 'Popular on TV', tmdb('popular', 'tv'), 'landscape', 'tmdb', ''),
        (6205, 'New Episodes This Week', tmdb('on_the_air', 'tv'), 'landscape', 'tmdb', ''),
        (6206, 'Airing Today', tmdb('airing_today', 'tv'), 'landscape', 'tmdb', ''),
        (6207, 'Top Rated TV', tmdb('top_rated', 'tv'), 'landscape', 'tmdb', ''),
    ] + [
        (6220 + i, name, genre('tv', gid), 'landscape', 'tmdb', GENRES)
        for i, (name, gid) in enumerate([
            ('Crime TV', 80), ('Drama Series', 18), ('Comedy Series', 35), ('Sci-Fi &amp; Fantasy', 10765),
            ('Action &amp; Adventure', 10759), ('Mysteries', 9648), ('Animated Series', 16),
            ('Docuseries', 99), ('Reality TV', 10764), ('Kids', 10762)])
    ],
    'movies': [
        (6302, 'Continue Watching', tmdb('trakt_inprogress', 'movie'), 'landscape', 'tmdb', TRAKT),
        (6301, 'Trending Movies', tmdb('trending_week', 'movie'), 'landscape', 'tmdb', ''),
        (6303, 'Top 10 Movies Today', tmdb('trending_day', 'movie'), 'top10', 'tmdb', TOP10),
        (6304, 'Popular Movies', tmdb('popular', 'movie'), 'landscape', 'tmdb', ''),
        (6305, 'In Cinemas Now', tmdb('now_playing', 'movie'), 'landscape', 'tmdb', ''),
        (6306, 'Coming Soon', tmdb('upcoming', 'movie'), 'landscape', 'tmdb', ''),
        (6307, 'Top Rated Movies', tmdb('top_rated', 'movie'), 'landscape', 'tmdb', ''),
    ] + [
        (6320 + i, name, genre('movie', gid), 'landscape', 'tmdb', GENRES)
        for i, (name, gid) in enumerate([
            ('Action Movies', 28), ('Comedies', 35), ('Thrillers', 53), ('Horror Movies', 27),
            ('Sci-Fi Movies', 878), ('Dramas', 18), ('Crime Movies', 80), ('Family Movies', 10751),
            ('Animated Movies', 16), ('Romantic Movies', 10749), ('Documentaries', 99)])
    ],
    'mylist': [
        (6401, 'Favourites', 'favourites://', 'poster', 'default', ''),
        (6402, 'Watchlist: Movies', tmdb('trakt_watchlist', 'movie'), 'landscape', 'tmdb', TRAKT),
        (6403, 'Watchlist: TV Shows', tmdb('trakt_watchlist', 'tv'), 'landscape', 'tmdb', TRAKT),
        (6404, 'In Progress (Library)', 'videodb://inprogresstvshows/', 'landscape', 'default', 'Library.HasContent(tvshows)'),
        (6405, 'Recently Added Movies', 'videodb://recentlyaddedmovies/', 'landscape', 'default', 'Library.HasContent(movies)'),
        (6406, 'Recently Added Episodes', 'videodb://recentlyaddedepisodes/', 'landscape', 'default', 'Library.HasContent(tvshows)'),
    ],
    'addons': [
        (6501, 'Video Add-ons', 'addons://sources/video/', 'icon', 'default', ''),
        (6502, 'Program Add-ons', 'addons://sources/executable/', 'icon', 'default', ''),
        (6503, 'Kodi', 'STATIC_KODI', 'icon', 'default', ''),
    ],
    'search': [
        (6601, 'Movies', tmdb('search', 'movie', f'&amp;query={QUERY}'), 'landscape', 'tmdb', ''),
        (6602, 'TV Shows', tmdb('search', 'tv', f'&amp;query={QUERY}'), 'landscape', 'tmdb', ''),
    ],
}

# tab -> (grouplist id, featured row id, hero kind)
TABS = {
    'home': (6100, 6101, 'billboard'),
    'tv': (6200, 6201, 'billboard'),
    'movies': (6300, 6301, 'billboard'),
    'mylist': (6400, 6401, 'info'),
    'search': (6600, 6601, 'info'),
    'addons': (6500, 6501, 'addon'),
}
NAV = [('home', 'Home'), ('tv', 'TV Shows'), ('movies', 'Movies'), ('mylist', 'My List'), ('addons', 'Add-ons')]

KODI_ITEMS = [
    ('Install from zip', 'DefaultAddonsZip.png', 'InstallFromZip', ''),
    ('Add-on browser', 'DefaultAddon.png', 'ActivateWindow(AddonBrowser)', ''),
    ('Search add-ons', 'DefaultAddonsSearch.png', 'ActivateWindow(AddonBrowser,addons://search/,return)', ''),
    ('Files', 'DefaultFolder.png', 'ActivateWindow(Videos,sources://video/,return)', ''),
    ('Live TV', 'DefaultPVRChannels.png', 'ActivateWindow(TVChannels)', 'System.HasPVRAddon'),
    ('Music', 'DefaultMusicAlbums.png', 'ActivateWindow(Music)', ''),
    ('Pictures', 'DefaultPicture.png', 'ActivateWindow(Pictures)', ''),
    ('TMDb Helper', f'special://home/addons/{TMDBH}/icon.png', f'Addon.OpenSettings({TMDBH})', ''),
    ('Skin settings', 'DefaultAddonSkin.png', 'ActivateWindow(SkinSettings)', ''),
    ('Settings', 'icons/settings.png', 'ActivateWindow(Settings)', ''),
    ('File manager', 'icons/filemanager.png', 'ActivateWindow(FileManager)', ''),
    ('Power', 'icons/power.png', 'ActivateWindow(ShutdownMenu)', ''),
]

ROW_H = {'landscape': 236, 'icon': 236, 'top10': 318, 'poster': 318}
ITEM_W = {'landscape': 340, 'icon': 340, 'top10': 330, 'poster': 204}


def featured_expr():
    return 'ControlGroup(9000).HasFocus | ControlGroup(9010).HasFocus | ControlGroup(300).HasFocus'


# --------------------------------------------------------------------------------------------
# Click actions
# --------------------------------------------------------------------------------------------

def open_details(ttype, tmdb_id_expr, focus=None):
    acts = [f'SetProperty(nc.d.type,{ttype},home)', f'SetProperty(nc.d.id,{tmdb_id_expr},home)']
    acts.append(f'SetFocus({focus})' if focus else 'ActivateWindow(1150)')
    return acts


def tmdb_click_actions(src='ListItem', in_details=False):
    """onclick list for an item coming from TMDb Helper."""
    is_type = lambda t: f'String.IsEqual({src}.DBType,{t})'
    tid = f'$INFO[{src}.Property(tmdb_id)]'
    focus = 201 if in_details else None
    out = []
    play_movie = f'RunScript({TMDBH},play=movie,tmdb_id={tid})'
    out.append((f'{is_type("movie")} + !Skin.HasSetting(nc.movie_info_first)', play_movie))
    for a in open_details('movie', tid, focus):
        out.append((f'{is_type("movie")} + Skin.HasSetting(nc.movie_info_first)', a))
    for a in open_details('tv', tid, focus):
        out.append((is_type('tvshow'), a))
    out.append((is_type('episode'),
                f'RunScript({TMDBH},play=tv,tmdb_id=$INFO[{src}.Property(tvshow.tmdb_id)],'
                f'season=$INFO[{src}.Season],episode=$INFO[{src}.Episode])'))
    return out


def onclick_xml(actions, indent):
    pad = '\t' * indent
    return ''.join(f'{pad}<onclick condition="{c}">{a}</onclick>\n' if c else f'{pad}<onclick>{a}</onclick>\n'
                   for c, a in actions)


# --------------------------------------------------------------------------------------------
# Rows
# --------------------------------------------------------------------------------------------

def row_xml(rid, label, path, style, click, cond, indent=3, onup=None, header_var=None, ondown=None, collapse=None, onback=None):
    t = '\t' * indent
    h = ROW_H[style]
    lh = h - 42
    vis = f'Integer.IsGreater(Container({rid}).NumItems,0) | Container({rid}).IsUpdating'
    x = f'{t}<control type="group" id="{rid + 10000}">\n'
    x += f'{t}\t<height>{h}</height>\n'
    x += f'{t}\t<visible>{vis}</visible>\n'
    if cond:
        x += f'{t}\t<visible>{cond}</visible>\n'
    if collapse:
        # hide rows above the focused one so the focused row sits at the top (streaming-app style);
        # they stay focusable so Up still walks back through them
        ahf = f'[{vis}]' + (f' + [{cond}]' if cond else '')
        x += f'{t}\t<visible allowhiddenfocus="{ahf}">{collapse}</visible>\n'
        x += f'{t}\t<animation effect="fade" start="0" end="100" time="200">Visible</animation>\n'
    x += (f'{t}\t<control type="label">\n{t}\t\t<left>90</left>\n{t}\t\t<top>0</top>\n{t}\t\t<width>1500</width>\n'
          f'{t}\t\t<height>40</height>\n{t}\t\t<font>nc_row</font>\n{t}\t\t<textcolor>nc_text</textcolor>\n'
          f'{t}\t\t<label>{header_var or label}</label>\n{t}\t</control>\n')
    # skeleton placeholders while loading
    x += f'{t}\t<control type="group">\n{t}\t\t<top>42</top>\n'
    x += f'{t}\t\t<visible>Container({rid}).IsUpdating + !Integer.IsGreater(Container({rid}).NumItems,0)</visible>\n'
    x += f'{t}\t\t<include content="NC_Skeleton_{style}" />\n{t}\t</control>\n'
    x += f'{t}\t<control type="fixedlist" id="{rid}">\n'
    x += (f'{t}\t\t<left>72</left>\n{t}\t\t<top>42</top>\n{t}\t\t<width>1848</width>\n{t}\t\t<height>{lh}</height>\n'
          f'{t}\t\t<orientation>horizontal</orientation>\n{t}\t\t<focusposition>0</focusposition>\n'
          f'{t}\t\t<movement>0</movement>\n{t}\t\t<scrolltime tween="cubic" easing="out">260</scrolltime>\n'
          f'{t}\t\t<preloaditems>2</preloaditems>\n')
    if onup:
        x += f'{t}\t\t<onup>{onup}</onup>\n'
    if ondown:
        x += f'{t}\t\t<ondown>{ondown}</ondown>\n'
    if onback:
        x += f'{t}\t\t<onback>{onback}</onback>\n'
    x += f'{t}\t\t<itemlayout width="{ITEM_W[style]}" height="{lh}">\n'
    x += f'{t}\t\t\t<include content="NC_Tile_{style}">\n{t}\t\t\t\t<param name="focused" value="false" />\n{t}\t\t\t\t<param name="list" value="{rid}" />\n{t}\t\t\t</include>\n'
    x += f'{t}\t\t</itemlayout>\n'
    x += f'{t}\t\t<focusedlayout width="{ITEM_W[style]}" height="{lh}">\n'
    x += f'{t}\t\t\t<include content="NC_Tile_{style}">\n{t}\t\t\t\t<param name="focused" value="true" />\n{t}\t\t\t\t<param name="list" value="{rid}" />\n{t}\t\t\t</include>\n'
    x += f'{t}\t\t</focusedlayout>\n'
    if click == 'tmdb':
        x += onclick_xml(tmdb_click_actions(), indent + 2)
    if path == 'STATIC_KODI':
        x += f'{t}\t\t<content>\n'
        for name, icon, action, vcond in KODI_ITEMS:
            x += f'{t}\t\t\t<item>\n{t}\t\t\t\t<label>{name}</label>\n{t}\t\t\t\t<icon>{icon}</icon>\n'
            x += f'{t}\t\t\t\t<onclick>{action}</onclick>\n'
            if vcond:
                x += f'{t}\t\t\t\t<visible>{vcond}</visible>\n'
            x += f'{t}\t\t\t</item>\n'
        x += f'{t}\t\t</content>\n'
    else:
        limit = ' limit="10"' if style == 'top10' else ' limit="40"'
        x += f'{t}\t\t<content target="videos"{limit}>{path}</content>\n'
    x += f'{t}\t</control>\n{t}</control>\n'
    return x


# --------------------------------------------------------------------------------------------
# Hero variables
# --------------------------------------------------------------------------------------------

HERO_FIELDS = {
    # name: list of candidate infolabels (first non-empty wins)
    'fanart': ['Art(fanart)', 'Art(tvshow.fanart)', 'Art(landscape)', 'Art(thumb)'],
    'logo': ['Art(clearlogo)', 'Art(tvshow.clearlogo)'],
    'title': ['TVShowTitle', 'Title', 'Label'],
    'plot': ['Plot', 'PlotOutline', 'AddonSummary'],
    'year': ['Year'],
    'genre': ['Genre'],
    'rating': ['Rating'],
    'mpaa': ['Mpaa'],
    'dbtype': ['DBType'],
    'episode': ['Episode'],
    'season': ['Season'],
    'eptitle': ['Title'],
    'duration': ['Duration(mins)'],
    'icon': ['Icon'],
    'label': ['Label'],
}


def hero_variables():
    out = ''
    for name, cands in HERO_FIELDS.items():
        out += f'\t<variable name="NC_Hero_{name}">\n'
        for tab, (_, feat, _) in TABS.items():
            tabcond = f'String.IsEqual({TAB},{tab})' if tab != 'home' else f'[String.IsEqual({TAB},home) | String.IsEmpty({TAB})]'
            for c in cands:
                lbl = f'Container({feat}).ListItem.{c}'
                if name == 'title' and c == 'TVShowTitle':
                    pass
                out += f'\t\t<value condition="[{featured_expr()}] + {tabcond} + !String.IsEmpty({lbl})">$INFO[{lbl}]</value>\n'
        for c in cands:
            out += f'\t\t<value condition="!String.IsEmpty(ListItem.{c})">$INFO[ListItem.{c}]</value>\n'
        out += '\t</variable>\n'
    return out


# --------------------------------------------------------------------------------------------
# Includes (tiles, skeletons, hero, buttons)
# --------------------------------------------------------------------------------------------

def includes_xml():
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- Nocturne: shared layouts. Generated by tools/build_xml.py -->
<includes>
	<expression name="nc_featured">{featured_expr()}</expression>
	<expression name="nc_tab_home">String.IsEqual({TAB},home) | String.IsEmpty({TAB})</expression>
{''.join(f'	<expression name="nc_tab_{t}">String.IsEqual({TAB},{t})</expression>' + chr(10) for t in TABS if t != 'home')}
	<variable name="NC_TileArt">
		<value condition="String.IsEqual(ListItem.DBType,episode) + !String.IsEmpty(ListItem.Art(thumb))">$INFO[ListItem.Art(thumb)]</value>
		<value condition="!String.IsEmpty(ListItem.Art(landscape))">$INFO[ListItem.Art(landscape)]</value>
		<value condition="!String.IsEmpty(ListItem.Art(fanart))">$INFO[ListItem.Art(fanart)]</value>
		<value condition="!String.IsEmpty(ListItem.Art(tvshow.fanart))">$INFO[ListItem.Art(tvshow.fanart)]</value>
		<value condition="!String.IsEmpty(ListItem.Art(thumb))">$INFO[ListItem.Art(thumb)]</value>
		<value>$INFO[ListItem.Icon]</value>
	</variable>
	<variable name="NC_TileLogo">
		<value condition="!String.IsEmpty(ListItem.Art(clearlogo))">$INFO[ListItem.Art(clearlogo)]</value>
		<value>$INFO[ListItem.Art(tvshow.clearlogo)]</value>
	</variable>
	<variable name="NC_PosterArt">
		<value condition="!String.IsEmpty(ListItem.Art(poster))">$INFO[ListItem.Art(poster)]</value>
		<value condition="!String.IsEmpty(ListItem.Art(tvshow.poster))">$INFO[ListItem.Art(tvshow.poster)]</value>
		<value condition="!String.IsEmpty(ListItem.Art(thumb))">$INFO[ListItem.Art(thumb)]</value>
		<value>$INFO[ListItem.Icon]</value>
	</variable>
	<variable name="NC_TileTitle">
		<value condition="String.IsEqual(ListItem.DBType,episode)">$INFO[ListItem.TVShowTitle]</value>
		<value condition="!String.IsEmpty(ListItem.Title)">$INFO[ListItem.Title]</value>
		<value>$INFO[ListItem.Label]</value>
	</variable>

	<!-- Landscape tile: 320x180, used for most rows -->
	<include name="NC_Tile_landscape">
		<param name="focused">false</param>
		<definition>
			<control type="group">
				<left>18</left>
				<top>7</top>
				<width>320</width>
				<height>180</height>
				<animation effect="zoom" start="100" end="107" center="160,90" time="220" tween="cubic" easing="out" condition="$PARAM[focused] + Control.HasFocus($PARAM[list])">Conditional</animation>
				<control type="image">
					<texture border="12" colordiffuse="nc_tile">nc/rounded.png</texture>
				</control>
				<control type="label">
					<left>20</left>
					<top>60</top>
					<width>280</width>
					<height>60</height>
					<align>center</align>
					<aligny>center</aligny>
					<font>nc_tile_small</font>
					<textcolor>nc_faint</textcolor>
					<label>$VAR[NC_TileTitle]</label>
				</control>
				<control type="image">
					<aspectratio>scale</aspectratio>
					<fadetime>200</fadetime>
					<texture background="true" diffuse="nc/mask_tile.png">$VAR[NC_TileArt]</texture>
				</control>
				<control type="group">
					<visible>String.IsEmpty(ListItem.Art(landscape)) | String.IsEqual(ListItem.DBType,episode)</visible>
					<control type="image">
						<texture colordiffuse="E6000000" diffuse="nc/mask_tile.png">nc/grad_bottom.png</texture>
					</control>
					<control type="image">
						<left>16</left>
						<top>96</top>
						<width>190</width>
						<height>66</height>
						<aspectratio align="left" aligny="bottom">keep</aspectratio>
						<texture background="true">$VAR[NC_TileLogo]</texture>
						<visible>!String.IsEqual(ListItem.DBType,episode)</visible>
					</control>
					<control type="textbox">
						<left>16</left>
						<top>92</top>
						<width>288</width>
						<height>72</height>
						<aligny>bottom</aligny>
						<font>nc_tile</font>
						<textcolor>nc_text</textcolor>
						<shadowcolor>80000000</shadowcolor>
						<label>$VAR[NC_TileTitle]</label>
						<visible>String.IsEmpty(ListItem.Art(clearlogo)) + String.IsEmpty(ListItem.Art(tvshow.clearlogo)) | String.IsEqual(ListItem.DBType,episode)</visible>
					</control>
				</control>
				<control type="label">
					<left>16</left>
					<top>12</top>
					<width>288</width>
					<height>30</height>
					<font>nc_badge</font>
					<textcolor>nc_text</textcolor>
					<shadowcolor>C0000000</shadowcolor>
					<label>S$INFO[ListItem.Season]:E$INFO[ListItem.Episode]$INFO[ListItem.Title,  ·  ]</label>
					<visible>String.IsEqual(ListItem.DBType,episode)</visible>
				</control>
				<control type="progress">
					<left>16</left>
					<top>166</top>
					<width>288</width>
					<height>5</height>
					<texturebg colordiffuse="66FFFFFF">colors/white.png</texturebg>
					<midtexture colordiffuse="nc_accent">colors/white.png</midtexture>
					<info>ListItem.PercentPlayed</info>
					<visible>Integer.IsGreater(ListItem.PercentPlayed,0)</visible>
				</control>
				<control type="image">
					<left>-5</left>
					<top>-5</top>
					<width>330</width>
					<height>190</height>
					<texture border="14" colordiffuse="white">nc/outline.png</texture>
					<visible>$PARAM[focused] + Control.HasFocus($PARAM[list])</visible>
				</control>
			</control>
		</definition>
	</include>

	<!-- Icon tile: add-ons and Kodi shortcuts -->
	<include name="NC_Tile_icon">
		<param name="focused">false</param>
		<definition>
			<control type="group">
				<left>18</left>
				<top>7</top>
				<width>320</width>
				<height>180</height>
				<animation effect="zoom" start="100" end="107" center="160,90" time="220" tween="cubic" easing="out" condition="$PARAM[focused] + Control.HasFocus($PARAM[list])">Conditional</animation>
				<control type="image">
					<texture border="12" colordiffuse="nc_tile">nc/rounded.png</texture>
				</control>
				<control type="image">
					<aspectratio>scale</aspectratio>
					<texture background="true" colordiffuse="40FFFFFF" diffuse="nc/mask_tile.png">$INFO[ListItem.Art(fanart)]</texture>
				</control>
				<control type="image">
					<left>105</left>
					<top>18</top>
					<width>110</width>
					<height>110</height>
					<aspectratio>keep</aspectratio>
					<texture background="true">$INFO[ListItem.Icon]</texture>
				</control>
				<control type="label">
					<left>12</left>
					<top>132</top>
					<width>296</width>
					<height>40</height>
					<align>center</align>
					<aligny>center</aligny>
					<font>nc_icon_label</font>
					<textcolor>nc_text</textcolor>
					<label>$INFO[ListItem.Label]</label>
				</control>
				<control type="image">
					<left>-5</left>
					<top>-5</top>
					<width>330</width>
					<height>190</height>
					<texture border="14" colordiffuse="white">nc/outline.png</texture>
					<visible>$PARAM[focused] + Control.HasFocus($PARAM[list])</visible>
				</control>
			</control>
		</definition>
	</include>

	<!-- Poster tile -->
	<include name="NC_Tile_poster">
		<param name="focused">false</param>
		<definition>
			<control type="group">
				<left>18</left>
				<top>12</top>
				<width>166</width>
				<height>250</height>
				<animation effect="zoom" start="100" end="106" center="83,125" time="220" tween="cubic" easing="out" condition="$PARAM[focused] + Control.HasFocus($PARAM[list])">Conditional</animation>
				<control type="image">
					<texture border="12" colordiffuse="nc_tile">nc/rounded.png</texture>
				</control>
				<control type="textbox">
					<left>12</left>
					<top>12</top>
					<width>142</width>
					<height>226</height>
					<align>center</align>
					<aligny>center</aligny>
					<font>nc_tile_small</font>
					<textcolor>nc_dim</textcolor>
					<label>$VAR[NC_TileTitle]</label>
				</control>
				<control type="image">
					<aspectratio>scale</aspectratio>
					<fadetime>200</fadetime>
					<texture background="true" diffuse="nc/mask_poster.png">$VAR[NC_PosterArt]</texture>
				</control>
				<control type="image">
					<left>-5</left>
					<top>-5</top>
					<width>176</width>
					<height>260</height>
					<texture border="14" colordiffuse="white">nc/outline.png</texture>
					<visible>$PARAM[focused] + Control.HasFocus($PARAM[list])</visible>
				</control>
			</control>
		</definition>
	</include>

	<!-- Top 10 tile: big outlined rank number + poster -->
	<include name="NC_Tile_top10">
		<param name="focused">false</param>
		<definition>
			<control type="group">
				<left>18</left>
				<top>0</top>
				<control type="label">
					<left>-3</left>
					<top>-14</top>
					<width>200</width>
					<height>290</height>
					<align>right</align>
					<aligny>bottom</aligny>
					<font>nc_top10</font>
					<textcolor>FF5A5A60</textcolor>
					<label>$INFO[ListItem.CurrentItem]</label>
				</control>
				<control type="label">
					<left>3</left>
					<top>-14</top>
					<width>200</width>
					<height>290</height>
					<align>right</align>
					<aligny>bottom</aligny>
					<font>nc_top10</font>
					<textcolor>FF5A5A60</textcolor>
					<label>$INFO[ListItem.CurrentItem]</label>
				</control>
				<control type="label">
					<left>0</left>
					<top>-17</top>
					<width>200</width>
					<height>290</height>
					<align>right</align>
					<aligny>bottom</aligny>
					<font>nc_top10</font>
					<textcolor>FF5A5A60</textcolor>
					<label>$INFO[ListItem.CurrentItem]</label>
				</control>
				<control type="label">
					<left>0</left>
					<top>-11</top>
					<width>200</width>
					<height>290</height>
					<align>right</align>
					<aligny>bottom</aligny>
					<font>nc_top10</font>
					<textcolor>FF5A5A60</textcolor>
					<label>$INFO[ListItem.CurrentItem]</label>
				</control>
				<control type="label">
					<left>0</left>
					<top>-14</top>
					<width>200</width>
					<height>290</height>
					<align>right</align>
					<aligny>bottom</aligny>
					<font>nc_top10</font>
					<textcolor>nc_bg</textcolor>
					<label>$INFO[ListItem.CurrentItem]</label>
				</control>
				<control type="group">
					<left>140</left>
					<top>12</top>
					<width>166</width>
					<height>250</height>
					<animation effect="zoom" start="100" end="106" center="83,125" time="220" tween="cubic" easing="out" condition="$PARAM[focused] + Control.HasFocus($PARAM[list])">Conditional</animation>
					<control type="image">
						<texture border="12" colordiffuse="nc_tile">nc/rounded.png</texture>
					</control>
					<control type="image">
						<aspectratio>scale</aspectratio>
						<fadetime>200</fadetime>
						<texture background="true" diffuse="nc/mask_poster.png">$VAR[NC_PosterArt]</texture>
					</control>
					<control type="image">
						<left>-5</left>
						<top>-5</top>
						<width>176</width>
						<height>260</height>
						<texture border="14" colordiffuse="white">nc/outline.png</texture>
						<visible>$PARAM[focused] + Control.HasFocus($PARAM[list])</visible>
					</control>
				</control>
			</control>
		</definition>
	</include>

	<include name="NC_Skeleton_landscape">
		<control type="grouplist">
			<left>90</left>
			<top>7</top>
			<width>1830</width>
			<height>180</height>
			<orientation>horizontal</orientation>
			<itemgap>20</itemgap>
			<usecontrolcoords>true</usecontrolcoords>
			{''.join('<control type="image"><width>320</width><height>180</height><texture border="12" colordiffuse="nc_tile">nc/rounded.png</texture><animation effect="fade" start="100" end="45" time="700" pulse="true" condition="true">Conditional</animation></control>' for _ in range(6))}
		</control>
	</include>
	<include name="NC_Skeleton_icon">
		<include>NC_Skeleton_landscape</include>
	</include>
	<include name="NC_Skeleton_poster">
		<control type="grouplist">
			<left>90</left>
			<top>12</top>
			<width>1830</width>
			<height>250</height>
			<orientation>horizontal</orientation>
			<itemgap>38</itemgap>
			{''.join('<control type="image"><width>166</width><height>250</height><texture border="12" colordiffuse="nc_tile">nc/rounded.png</texture><animation effect="fade" start="100" end="45" time="700" pulse="true" condition="true">Conditional</animation></control>' for _ in range(10))}
		</control>
	</include>
	<include name="NC_Skeleton_top10">
		<control type="grouplist">
			<left>230</left>
			<top>12</top>
			<width>1700</width>
			<height>250</height>
			<orientation>horizontal</orientation>
			<itemgap>164</itemgap>
			{''.join('<control type="image"><width>166</width><height>250</height><texture border="12" colordiffuse="nc_tile">nc/rounded.png</texture><animation effect="fade" start="100" end="45" time="700" pulse="true" condition="true">Conditional</animation></control>' for _ in range(6))}
		</control>
	</include>

</includes>
'''



def hero_button(bid, width, label, icon, actions, extra_vis='', nav=''):
    acts = ''.join(f'\n\t\t\t\t\t<onclick condition="{c}">{a}</onclick>' if c else f'\n\t\t\t\t\t<onclick>{a}</onclick>'
                   for c, a in actions)
    vis = f'\n\t\t\t\t<visible>{extra_vis}</visible>' if extra_vis else ''
    return f"""			<control type="group">
				<width>{width}</width>
				<height>66</height>{vis}
				<animation effect="zoom" start="100" end="105" center="auto" time="180" tween="cubic" easing="out" condition="Control.HasFocus({bid})">Conditional</animation>
				<control type="button" id="{bid}">
					<width>{width}</width>
					<height>66</height>
					<textoffsetx>70</textoffsetx>
					<textwidth>{width - 86}</textwidth>
					<aligny>center</aligny>
					<font>nc_button</font>
					<textcolor>nc_text</textcolor>
					<focusedcolor>FF0A0A0B</focusedcolor>
					<label>{label}</label>
					<texturefocus border="12" colordiffuse="FFF5F5F5">nc/rounded.png</texturefocus>
					<texturenofocus border="12" colordiffuse="nc_button_alt">nc/rounded.png</texturenofocus>{acts}{nav}
				</control>
				<control type="image">
					<left>26</left>
					<top>18</top>
					<width>30</width>
					<height>30</height>
					<texture colordiffuse="nc_text">nc/icon_{icon}.png</texture>
					<visible>!Control.HasFocus({bid})</visible>
				</control>
				<control type="image">
					<left>26</left>
					<top>18</top>
					<width>30</width>
					<height>30</height>
					<texture colordiffuse="FF0A0A0B">nc/icon_{icon}.png</texture>
					<visible>Control.HasFocus({bid})</visible>
				</control>
			</control>
"""


def hero_exprs():
    """Boolean twins of the hero variables (Kodi can't test $VAR in conditions)."""
    out = ''
    def conds(c):
        res = []
        for tab, (_, feat, _) in TABS.items():
            tabcond = f'String.IsEqual({TAB},{tab})' if tab != 'home' else f'[String.IsEqual({TAB},home) | String.IsEmpty({TAB})]'
            res.append(f'[[{featured_expr()}] + {tabcond} + {c.format(src=f"Container({feat}).ListItem")}]')
        res.append(f'[![{featured_expr()}] + {c.format(src="ListItem")}]')
        return ' | '.join(res)
    for name, cands in HERO_FIELDS.items():
        any_nonempty = ' | '.join(f'!String.IsEmpty({{src}}.{c})' for c in cands)
        out += f'\t<expression name="nc_hero_has_{name}">{conds("[" + any_nonempty + "]")}</expression>\n'
    out += f'\t<expression name="nc_hero_is_episode">{conds("String.IsEqual({src}.DBType,episode)")}</expression>\n'
    return out


def hero_info():
    V = 'NC_Hero_'
    def lab(var, color='nc_dim', vis=None, suffix=''):
        v = f'\n\t\t\t\t\t<visible>{vis}</visible>' if vis else ''
        return f"""				<control type="label">
					<width>auto</width>
					<height>36</height>
					<font>nc_meta</font>
					<textcolor>{color}</textcolor>
					<label>$VAR[{V}{var}]{suffix}</label>{v}
				</control>
"""
    return f"""			<control type="image">
				<left>90</left>
				<top>130</top>
				<width>640</width>
				<height>190</height>
				<aspectratio align="left" aligny="bottom">keep</aspectratio>
				<fadetime>200</fadetime>
				<texture background="true">$VAR[{V}logo]</texture>
			</control>
			<control type="textbox">
				<left>90</left>
				<top>178</top>
				<width>900</width>
				<height>152</height>
				<aligny>center</aligny>
				<font>nc_hero_small</font>
				<textcolor>nc_text</textcolor>
				<shadowcolor>66000000</shadowcolor>
				<label>$VAR[{V}title]</label>
				<visible>!$EXP[nc_hero_has_logo]</visible>
			</control>
			<control type="grouplist">
				<left>90</left>
				<top>338</top>
				<width>1100</width>
				<height>36</height>
				<orientation>horizontal</orientation>
				<itemgap>18</itemgap>
				<control type="label">
					<width>auto</width>
					<height>36</height>
					<font>nc_meta</font>
					<textcolor>nc_text</textcolor>
					<label>S$VAR[{V}season]:E$VAR[{V}episode]  $VAR[{V}eptitle]</label>
					<visible>$EXP[nc_hero_is_episode]</visible>
				</control>
				<control type="image">
					<width>24</width>
					<height>36</height>
					<aspectratio>keep</aspectratio>
					<texture colordiffuse="FFF5C518">nc/icon_star.png</texture>
					<visible>$EXP[nc_hero_has_rating]</visible>
				</control>
{lab('rating', 'nc_text', '$EXP[nc_hero_has_rating]')}{lab('year', vis='$EXP[nc_hero_has_year]')}{lab('mpaa', vis='$EXP[nc_hero_has_mpaa]')}{lab('duration', vis='$EXP[nc_hero_has_duration] + !$EXP[nc_hero_is_episode]', suffix=' min')}{lab('genre', vis='$EXP[nc_hero_has_genre]')}			</control>
			<control type="textbox">
				<left>90</left>
				<top>388</top>
				<width>820</width>
				<height>112</height>
				<font>nc_plot</font>
				<textcolor>nc_dim</textcolor>
				<label>$VAR[{V}plot]</label>
			</control>
"""

# --------------------------------------------------------------------------------------------
# Home window
# --------------------------------------------------------------------------------------------

def nav_button(bid, tab, label):
    active = f'String.IsEqual({TAB},{tab})' + (f' | String.IsEmpty({TAB})' if tab == 'home' else '')
    return f'''				<control type="button" id="{bid}">
					<width>auto</width>
					<height>58</height>
					<textoffsetx>24</textoffsetx>
					<aligny>center</aligny>
					<font>nc_nav</font>
					<textcolor>nc_dim</textcolor>
					<focusedcolor>FF0A0A0B</focusedcolor>
					<label>$VAR[NC_NavLabel_{tab}]</label>
					<texturefocus border="28" colordiffuse="FFF5F5F5">nc/pill.png</texturefocus>
					<texturenofocus border="28" colordiffuse="$VAR[NC_NavBg_{tab}]">nc/pill.png</texturenofocus>
					<onclick>SetProperty(nc.tab,{tab},home)</onclick>
					<ondown condition="Control.IsVisible(300)">300</ondown>
					{tab_nav('ondown', '!Control.IsVisible(300)', chr(9)*5)}
				</control>
'''


def nav_vars():
    out = ''
    for i, (tab, label) in enumerate(NAV):
        active = f'String.IsEqual({TAB},{tab})' + (f' | String.IsEmpty({TAB})' if tab == 'home' else '')
        out += f'''	<variable name="NC_NavLabel_{tab}">
		<value condition="!Control.HasFocus({9001 + i}) + [{active}]">[COLOR nc_text][B]{label}[/B][/COLOR]</value>
		<value>{label}</value>
	</variable>
	<variable name="NC_NavBg_{tab}">
		<value condition="{active}">1FFFFFFF</value>
		<value>00FFFFFF</value>
	</variable>
'''
    out += '\t<variable name="NC_TabGroup">\n'
    for tab, (gid, _, _) in TABS.items():
        cond = f'String.IsEqual({TAB},{tab})' if tab != 'home' else f'String.IsEmpty({TAB})'
        out += f'\t\t<value condition="{cond}">{gid}</value>\n'
    out += '\t\t<value>6100</value>\n\t</variable>\n'
    return out


def nav_xml(indent=5, **dirs):
    """Explicit navigation for controls nested in groups (grouplists only wire their direct children)."""
    t = '\t' * indent
    out = ''
    for d, v in dirs.items():
        if v is None:
            continue
        if isinstance(v, str) and '<' in v:
            out += f'\n{t}{v}'
        else:
            out += f'\n{t}<{d}>{v}</{d}>'
    return out


BILLBOARD_TABS = ' | '.join(
    f'String.IsEqual(Window(Home).Property(nc.tab),{t})' for t in ('home', 'tv', 'movies')) + ' | String.IsEmpty(Window(Home).Property(nc.tab))'


def tab_nav(tag='ondown', extra='', indent='\t\t\t'):
    """Conditional SetFocus per tab ($VAR is not resolved in navigation tags)."""
    lines = []
    for tab, (gid, _, _) in TABS.items():
        cond = f'String.IsEqual({TAB},{tab})' + (f' | String.IsEmpty({TAB})' if tab == 'home' else '')
        full = f'{extra} + [{cond}]' if extra else cond
        lines.append(f'{indent}<{tag} condition="{full}">SetFocus({gid})</{tag}>')
    return '\n'.join(lines).lstrip('\t')


def hero_button_actions(action):
    """Billboard actions for the featured item of the current tab."""
    out = []
    for tab, (_, feat, kind) in TABS.items():
        if kind != 'billboard':
            continue
        tabcond = f'[String.IsEqual({TAB},{tab})' + (f' | String.IsEmpty({TAB})]' if tab == 'home' else ']')
        src = f'Container({feat}).ListItem'
        tid = f'$INFO[{src}.Property(tmdb_id)]'
        mv = f'{tabcond} + String.IsEqual({src}.DBType,movie)'
        tv = f'{tabcond} + String.IsEqual({src}.DBType,tvshow)'
        if action == 'play':
            out.append((mv, f'RunScript({TMDBH},play=movie,tmdb_id={tid})'))
            out.append((tv, f'RunScript({TMDBH},play=tv,tmdb_id={tid},season=1,episode=1)'))
        else:
            for a in open_details('movie', tid):
                out.append((mv, a))
            for a in open_details('tv', tid):
                out.append((tv, a))
    return out


def home_xml():
    rows_xml = ''
    for tab, (gid, feat, kind) in TABS.items():
        tabexp = f'$EXP[nc_tab_{tab}]'
        onup = '300' if kind == 'billboard' else '9000'
        anim = ''
        if kind == 'billboard':
            anim = (f'\t\t\t<animation effect="slide" start="0,0" end="0,150" time="320" tween="cubic" easing="out" '
                    f'condition="!ControlGroup({gid}).HasFocus">Conditional</animation>\n')
        rows_xml += f'''		<control type="grouplist" id="{gid}">
			<left>0</left>
			<top>560</top>
			<width>1920</width>
			<height>6000</height>
			<orientation>vertical</orientation>
			<itemgap>0</itemgap>
			<scrolltime tween="cubic" easing="out">300</scrolltime>
			<onup>{onup}</onup>
			<defaultcontrol always="true">{ROWS[tab][0][0] + 10000}</defaultcontrol>
			<visible>{tabexp}</visible>
			<include>NC_TabFade</include>
{anim}'''
        if tab == 'search':
            rows_xml += '''			<control type="group">
				<height>60</height>
				<control type="label">
					<left>90</left>
					<width>1700</width>
					<height>50</height>
					<font>nc_section</font>
					<textcolor>nc_text</textcolor>
					<label>Results for “$INFO[Skin.String(nc.search)]”</label>
				</control>
			</control>
'''
        rows = ROWS[tab]
        for i, r in enumerate(rows):
            up = onup if i == 0 else rows[i - 1][0] + 10000
            down = rows[i + 1][0] + 10000 if i + 1 < len(rows) else None
            later = [f'!Control.HasFocus({q[0]})' for q in rows[i + 1:]]
            rows_xml += row_xml(*r, onup=up, ondown=down, collapse=' + '.join(later) or None,
                                onback=f'SetFocus({onup})')
        rows_xml += '\t\t</control>\n'

    hero_play = hero_button_actions('play')
    hero_more = hero_button_actions('info')

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- Nocturne home screen. Generated by tools/build_xml.py - edit the generator, not this file. -->
<window>
	<defaultcontrol always="false">9001</defaultcontrol>
	<backgroundcolor>nc_bg</backgroundcolor>
	<onload condition="String.IsEmpty({TAB})">SetProperty(nc.tab,home,home)</onload>
	<!-- Deferred: opening a modal dialog straight from onload would block Kodi's startup sequence -->
	<onload condition="!Skin.HasSetting(nc.welcomed) + System.HasAddon({TMDBH}) + !System.HasAlarm(nc_welcome)">AlarmClock(nc_welcome,ActivateWindow(1152),00:04,silent)</onload>
	<controls>
		<include>DefaultBackground</include>
		<control type="image">
			<include>FullScreenDimensions</include>
			<texture colordiffuse="nc_bg">colors/white.png</texture>
		</control>

		<!-- ===== Billboard artwork ===== -->
		<control type="group">
			<visible>!$EXP[nc_tab_addons]</visible>
			<animation effect="fade" start="0" end="100" time="400">WindowOpen</animation>
			<control type="image">
				<left>540</left>
				<top>0</top>
				<width>1380</width>
				<height>776</height>
				<aspectratio>scale</aspectratio>
				<fadetime>350</fadetime>
				<texture background="true">$VAR[NC_Hero_fanart]</texture>
			</control>
			<control type="image">
				<left>538</left>
				<top>0</top>
				<width>820</width>
				<height>776</height>
				<texture colordiffuse="nc_bg">nc/grad_left.png</texture>
			</control>
			<control type="image">
				<left>540</left>
				<top>380</top>
				<width>1380</width>
				<height>400</height>
				<texture colordiffuse="nc_bg">nc/grad_bottom.png</texture>
			</control>
			<control type="image">
				<left>540</left>
				<top>0</top>
				<width>1380</width>
				<height>180</height>
				<texture colordiffuse="A0000000" flipy="true">nc/grad_top.png</texture>
			</control>
		</control>

		<!-- ===== Hero info (movies / TV / lists) ===== -->
		<control type="group">
			<visible>!$EXP[nc_tab_addons]</visible>
			<visible>$EXP[nc_hero_has_title]</visible>
			<animation effect="fade" time="250">VisibleChange</animation>
{hero_info()}
		</control>
		<control type="group">
			<visible>!$EXP[nc_tab_addons] + !$EXP[nc_hero_has_title]</visible>
			<control type="label">
				<left>90</left>
				<top>300</top>
				<width>1000</width>
				<height>60</height>
				<font>nc_section</font>
				<textcolor>nc_dim</textcolor>
				<label>$VAR[NC_EmptyHeroLabel]</label>
			</control>
		</control>

		<!-- ===== Hero info (add-ons tab) ===== -->
		<control type="group">
			<visible>$EXP[nc_tab_addons]</visible>
			<control type="image">
				<left>860</left>
				<top>0</top>
				<width>1060</width>
				<height>596</height>
				<aspectratio>scale</aspectratio>
				<fadetime>300</fadetime>
				<texture background="true" colordiffuse="99FFFFFF">$VAR[NC_Hero_fanart]</texture>
			</control>
			<control type="image">
				<left>858</left>
				<top>0</top>
				<width>700</width>
				<height>596</height>
				<texture colordiffuse="nc_bg">nc/grad_left.png</texture>
			</control>
			<control type="image">
				<left>860</left>
				<top>300</top>
				<width>1060</width>
				<height>300</height>
				<texture colordiffuse="nc_bg">nc/grad_bottom.png</texture>
			</control>
			<control type="image">
				<left>90</left>
				<top>150</top>
				<width>180</width>
				<height>180</height>
				<aspectratio>keep</aspectratio>
				<texture background="true">$VAR[NC_Hero_icon]</texture>
			</control>
			<control type="label">
				<left>300</left>
				<top>180</top>
				<width>1000</width>
				<height>80</height>
				<font>nc_hero_small</font>
				<textcolor>nc_text</textcolor>
				<label>$VAR[NC_Hero_label]</label>
			</control>
			<control type="textbox">
				<left>300</left>
				<top>270</top>
				<width>820</width>
				<height>112</height>
				<font>nc_plot</font>
				<textcolor>nc_dim</textcolor>
				<label>$VAR[NC_Hero_plot]</label>
			</control>
		</control>

		<!-- ===== Billboard buttons ===== -->
		<control type="grouplist" id="300">
			<left>90</left>
			<top>520</top>
			<width>900</width>
			<height>76</height>
			<orientation>horizontal</orientation>
			<itemgap>18</itemgap>
			<usecontrolcoords>false</usecontrolcoords>
			<onup>9000</onup>
			{tab_nav('ondown')}
			<defaultcontrol always="true">301</defaultcontrol>
			<visible>$EXP[nc_tab_home] | $EXP[nc_tab_tv] | $EXP[nc_tab_movies]</visible>
			<visible allowhiddenfocus="{BILLBOARD_TABS}">!ControlGroup(6100).HasFocus + !ControlGroup(6200).HasFocus + !ControlGroup(6300).HasFocus</visible>
			<animation effect="fade" start="0" end="100" time="250">Visible</animation>
			<animation effect="fade" start="100" end="0" time="150">Hidden</animation>
{hero_button(301, 196, 'Play', 'play', hero_play, nav=nav_xml(onleft=302, onright=302, onup=9000, onback='SetFocus(9000)', ondown=tab_nav('ondown', indent=chr(9)*5)))}{hero_button(302, 250, 'More Info', 'info', hero_more, nav=nav_xml(onleft=301, onright=301, onup=9000, onback='SetFocus(9000)', ondown=tab_nav('ondown', indent=chr(9)*5)))}		</control>

		<!-- ===== Rows ===== -->
{rows_xml}
		<!-- My List empty state -->
		<control type="group">
			<visible>$EXP[nc_tab_mylist]</visible>
			<visible>!Control.IsVisible(16401) + !Control.IsVisible(16402) + !Control.IsVisible(16403) + !Control.IsVisible(16404) + !Control.IsVisible(16405) + !Control.IsVisible(16406)</visible>
			<control type="textbox">
				<left>90</left>
				<top>620</top>
				<width>1100</width>
				<height>200</height>
				<font>nc_plot</font>
				<textcolor>nc_dim</textcolor>
				<label>[B][COLOR nc_text]Your list is empty[/COLOR][/B][CR]Long-press (or press C / Menu) on any title and choose [B]Add to favourites[/B] and it will appear here. Turn on Trakt in Skin settings to see your Trakt watchlist too.</label>
			</control>
		</control>
		<!-- Search: no query yet -->
		<control type="group">
			<visible>$EXP[nc_tab_search] + String.IsEmpty(Skin.String(nc.search))</visible>
			<control type="label">
				<left>90</left>
				<top>620</top>
				<width>1100</width>
				<height>60</height>
				<font>nc_plot</font>
				<textcolor>nc_dim</textcolor>
				<label>Select the search icon and type a movie or show name.</label>
			</control>
		</control>
		<!-- TMDb Helper missing -->
		<control type="group">
			<visible>!System.HasAddon({TMDBH})</visible>
			<control type="image">
				<include>FullScreenDimensions</include>
				<texture colordiffuse="E60A0A0B">colors/white.png</texture>
			</control>
			<control type="textbox">
				<left>460</left>
				<top>380</top>
				<width>1000</width>
				<height>220</height>
				<align>center</align>
				<font>nc_plot</font>
				<textcolor>nc_text</textcolor>
				<label>[B]TMDb Helper is needed for the rows on this screen.[/B][CR]Go to Add-ons › Kodi › Add-on browser › Install from repository › Kodi Add-on repository › Video add-ons › TheMovieDb Helper, or use Add-ons › Search add-ons.</label>
			</control>
		</control>

		<!-- ===== Top navigation ===== -->
		<control type="image">
			<left>0</left>
			<top>0</top>
			<width>1920</width>
			<height>150</height>
			<texture colordiffuse="nc_bg" flipy="true">nc/grad_top.png</texture>
		</control>
		<control type="image">
			<left>84</left>
			<top>40</top>
			<width>52</width>
			<height>52</height>
			<texture>nc/brand_mark.png</texture>
		</control>
		<control type="label">
			<left>140</left>
			<top>36</top>
			<width>300</width>
			<height>60</height>
			<aligny>center</aligny>
			<font>nc_brand</font>
			<textcolor>nc_accent</textcolor>
			<label>NOCTURNE</label>
		</control>
		<control type="grouplist" id="9000">
			<left>470</left>
			<top>37</top>
			<width>1100</width>
			<height>58</height>
			<orientation>horizontal</orientation>
			<itemgap>6</itemgap>
			<onright>9011</onright>
			<onleft>9013</onleft>
			{tab_nav('ondown')}
{''.join(nav_button(9001 + i, tab, label) for i, (tab, label) in enumerate(NAV))}		</control>
		<control type="grouplist" id="9010">
			<left>1570</left>
			<top>34</top>
			<width>260</width>
			<height>64</height>
			<orientation>horizontal</orientation>
			<align>right</align>
			<itemgap>14</itemgap>
			<onleft>9000</onleft>
			<onright>9000</onright>
			<ondown condition="Control.IsVisible(300)">300</ondown>
			{tab_nav('ondown', '!Control.IsVisible(300)')}
			<control type="button" id="9011">
				<width>64</width>
				<height>64</height>
				<label />
				<texturefocus>nc/nav_search_fo.png</texturefocus>
				<texturenofocus colordiffuse="$VAR[NC_SearchIconColor]">nc/nav_search.png</texturenofocus>
				<onclick>Skin.SetString(nc.search)</onclick>
				<onclick>SetProperty(nc.tab,search,home)</onclick>
				<onclick condition="!String.IsEmpty(Skin.String(nc.search))">AlarmClock(nc_searchfocus,SetFocus(6600),00:01,silent)</onclick>
			</control>
			<control type="button" id="9012">
				<width>64</width>
				<height>64</height>
				<label />
				<texturefocus>nc/nav_settings_fo.png</texturefocus>
				<texturenofocus colordiffuse="nc_dim">nc/nav_settings.png</texturenofocus>
				<onclick>ActivateWindow(SkinSettings)</onclick>
			</control>
			<control type="button" id="9013">
				<width>64</width>
				<height>64</height>
				<label />
				<texturefocus>nc/nav_power_fo.png</texturefocus>
				<texturenofocus colordiffuse="nc_dim">nc/nav_power.png</texturenofocus>
				<onclick>ActivateWindow(ShutdownMenu)</onclick>
			</control>
		</control>
		<control type="label">
			<left>1300</left>
			<top>34</top>
			<width>260</width>
			<height>64</height>
			<align>right</align>
			<aligny>center</aligny>
			<font>nc_small</font>
			<textcolor>nc_dim</textcolor>
			<label>$INFO[System.Time]</label>
		</control>
	</controls>
</window>
'''


def home_vars():
    out = '<?xml version="1.0" encoding="UTF-8"?>\n<!-- Generated by tools/build_xml.py -->\n<includes>\n'
    out += hero_variables()
    out += hero_exprs()
    out += nav_vars()
    out += '''	<variable name="NC_SearchIconColor">
		<value condition="String.IsEqual(Window(Home).Property(nc.tab),search)">nc_text</value>
		<value>nc_dim</value>
	</variable>
	<variable name="NC_EmptyHeroLabel">
		<value condition="String.IsEqual(Window(Home).Property(nc.tab),search)"></value>
		<value condition="String.IsEqual(Window(Home).Property(nc.tab),mylist)"></value>
		<value>Loading…</value>
	</variable>
	<include name="NC_TabFade">
		<animation effect="fade" start="0" end="100" time="300">Visible</animation>
	</include>
'''
    out += '</includes>\n'
    return out


# --------------------------------------------------------------------------------------------
# Details page (movie or show)
# --------------------------------------------------------------------------------------------

def details_xml():
    D = 'Container(50).ListItem'
    typ = 'Window(Home).Property(nc.d.type)'
    tid = 'Window(Home).Property(nc.d.id)'
    is_tv = f'String.IsEqual({typ},tv)'
    is_movie = f'String.IsEqual({typ},movie)'
    upnext = f'{is_tv} + Skin.HasSetting(nc.trakt) + Integer.IsGreater(Container(51).NumItems,0)'
    U = 'Container(51).ListItem'
    play_actions = [
        (is_movie, f'RunScript({TMDBH},play=movie,tmdb_id=$INFO[{tid}])'),
        (upnext, f'RunScript({TMDBH},play=tv,tmdb_id=$INFO[{tid}],season=$INFO[{U}.Season],episode=$INFO[{U}.Episode])'),
        (f'{is_tv} + ![{upnext}]', f'RunScript({TMDBH},play=tv,tmdb_id=$INFO[{tid}],season=1,episode=1)'),
    ]
    choose_actions = [
        (is_movie, f'RunScript({TMDBH},play=movie,tmdb_id=$INFO[{tid}],ignore_default=true)'),
        (upnext, f'RunScript({TMDBH},play=tv,tmdb_id=$INFO[{tid}],season=$INFO[{U}.Season],episode=$INFO[{U}.Episode],ignore_default=true)'),
        (f'{is_tv} + ![{upnext}]', f'RunScript({TMDBH},play=tv,tmdb_id=$INFO[{tid}],season=1,episode=1,ignore_default=true)'),
    ]

    ep_click = (f'RunScript({TMDBH},play=tv,tmdb_id=$INFO[{tid}],season=$INFO[ListItem.Season],'
                f'episode=$INFO[ListItem.Episode])')
    more_like = row_xml(1120, 'More Like This', tmdb('recommendations', '$INFO[Window(Home).Property(nc.d.type)]',
                                                        '&amp;tmdb_id=$INFO[Window(Home).Property(nc.d.id)]'),
                        'landscape', 'tmdb', '', indent=3, onup=1310)
    # Inside the details page, clicking a show/movie updates this page in place.
    more_like = more_like.replace('ActivateWindow(1150)', 'SetFocus(200)')

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- Nocturne details page (movie or TV show). Generated by tools/build_xml.py -->
<window type="window" id="1150">
	<defaultcontrol always="true">200</defaultcontrol>
	<backgroundcolor>nc_bg</backgroundcolor>
	<controls>
		<control type="image">
			<include>FullScreenDimensions</include>
			<texture colordiffuse="nc_bg">colors/white.png</texture>
		</control>
		<!-- data sources -->
		<control type="list" id="50">
			<left>-3000</left>
			<width>10</width>
			<height>10</height>
			<itemlayout width="10" height="10" />
			<focusedlayout width="10" height="10" />
			<content>{tmdb('details', f'$INFO[{typ}]', f'&amp;tmdb_id=$INFO[{tid}]')}</content>
		</control>
		<control type="list" id="51">
			<left>-3000</left>
			<width>10</width>
			<height>10</height>
			<itemlayout width="10" height="10" />
			<focusedlayout width="10" height="10" />
			<visible>{is_tv} + Skin.HasSetting(nc.trakt)</visible>
			<content>{tmdb('trakt_upnext', 'tv', f'&amp;tmdb_id=$INFO[{tid}]')}</content>
		</control>

		<!-- backdrop -->
		<control type="image">
			<left>360</left>
			<top>0</top>
			<width>1560</width>
			<height>878</height>
			<aspectratio>scale</aspectratio>
			<fadetime>400</fadetime>
			<texture background="true">$INFO[{D}.Art(fanart)]</texture>
		</control>
		<control type="image">
			<left>358</left>
			<top>0</top>
			<width>1000</width>
			<height>878</height>
			<texture colordiffuse="nc_bg">nc/grad_left.png</texture>
		</control>
		<control type="image">
			<left>360</left>
			<top>420</top>
			<width>1560</width>
			<height>460</height>
			<texture colordiffuse="nc_bg">nc/grad_bottom.png</texture>
		</control>

		<!-- loading -->
		<control type="label">
			<left>90</left>
			<top>300</top>
			<width>800</width>
			<height>60</height>
			<font>nc_section</font>
			<textcolor>nc_dim</textcolor>
			<label>Loading…</label>
			<visible>Container(50).IsUpdating | !Integer.IsGreater(Container(50).NumItems,0)</visible>
		</control>

		<!-- header -->
		<control type="group">
			<visible>Integer.IsGreater(Container(50).NumItems,0)</visible>
			<animation effect="fade" start="0" end="100" time="300">Visible</animation>
			<animation effect="slide" start="0,0" end="0,-60" time="300" tween="cubic" easing="out" condition="ControlGroup(600).HasFocus">Conditional</animation>
			<control type="image">
				<left>90</left>
				<top>90</top>
				<width>640</width>
				<height>190</height>
				<aspectratio align="left" aligny="bottom">keep</aspectratio>
				<texture background="true">$INFO[{D}.Art(clearlogo)]</texture>
			</control>
			<control type="textbox">
				<left>90</left>
				<top>90</top>
				<width>900</width>
				<height>190</height>
				<aligny>bottom</aligny>
				<font>nc_hero_small</font>
				<textcolor>nc_text</textcolor>
				<label>$INFO[{D}.Title]</label>
				<visible>String.IsEmpty({D}.Art(clearlogo))</visible>
			</control>
			<control type="grouplist">
				<left>90</left>
				<top>298</top>
				<width>1300</width>
				<height>36</height>
				<orientation>horizontal</orientation>
				<itemgap>18</itemgap>
				<control type="image">
					<width>24</width>
					<height>36</height>
					<aspectratio>keep</aspectratio>
					<texture colordiffuse="FFF5C518">nc/icon_star.png</texture>
					<visible>!String.IsEmpty({D}.Rating)</visible>
				</control>
				<control type="label">
					<width>auto</width>
					<height>36</height>
					<font>nc_meta</font>
					<textcolor>nc_text</textcolor>
					<label>$INFO[{D}.Rating]</label>
				</control>
				<control type="label">
					<width>auto</width>
					<height>36</height>
					<font>nc_meta</font>
					<textcolor>nc_dim</textcolor>
					<label>$INFO[{D}.Year]</label>
				</control>
				<control type="label">
					<width>auto</width>
					<height>36</height>
					<font>nc_meta</font>
					<textcolor>nc_dim</textcolor>
					<label>$INFO[{D}.Mpaa]</label>
				</control>
				<control type="label">
					<width>auto</width>
					<height>36</height>
					<font>nc_meta</font>
					<textcolor>nc_dim</textcolor>
					<label>$INFO[{D}.Duration(mins),, min]</label>
					<visible>{is_movie}</visible>
				</control>
				<control type="label">
					<width>auto</width>
					<height>36</height>
					<font>nc_meta</font>
					<textcolor>nc_dim</textcolor>
					<label>$INFO[{D}.Property(totalseasons),, Seasons]</label>
					<visible>{is_tv} + Integer.IsGreater({D}.Property(totalseasons),1)</visible>
				</control>
				<control type="label">
					<width>auto</width>
					<height>36</height>
					<font>nc_meta</font>
					<textcolor>nc_dim</textcolor>
					<label>$INFO[{D}.Genre]</label>
				</control>
			</control>
			<control type="textbox">
				<left>90</left>
				<top>348</top>
				<width>880</width>
				<height>150</height>
				<font>nc_plot</font>
				<textcolor>nc_dim</textcolor>
				<label>$INFO[{D}.Plot]</label>
				<autoscroll delay="6000" time="3000" repeat="8000">true</autoscroll>
			</control>
		</control>

		<!-- buttons -->
		<control type="grouplist" id="200">
			<left>90</left>
			<top>520</top>
			<width>1500</width>
			<height>76</height>
			<orientation>horizontal</orientation>
			<itemgap>18</itemgap>
			<ondown>600</ondown>
			<defaultcontrol always="true">201</defaultcontrol>
			<visible>Integer.IsGreater(Container(50).NumItems,0)</visible>
			<visible allowhiddenfocus="true">!ControlGroup(600).HasFocus</visible>
			<animation effect="fade" start="0" end="100" time="250">Visible</animation>
			<animation effect="fade" start="100" end="0" time="150">Hidden</animation>
{hero_button(201, 196, 'Play', 'play', [(c, a) for c, a in play_actions if c == is_movie], is_movie, nav=nav_xml(onleft=203, onright=204, ondown=600))}{hero_button(204, 400, '$VAR[NC_PlayLabel]', 'play', [(c, a) for c, a in play_actions if c != is_movie], is_tv, nav=nav_xml(onleft=201, onright=202, ondown=600))}{hero_button(202, 300, 'Choose Source', 'chevron', choose_actions, nav=nav_xml(onleft=204, onright=203, ondown=600))}{hero_button(203, 220, 'Trailer', 'play', [('', f'PlayMedia($INFO[{D}.Trailer])')], f'!String.IsEmpty({D}.Trailer)', nav=nav_xml(onleft=202, onright=201, ondown=600))}		</control>

		<!-- lower area: seasons, episodes, more like this -->
		<control type="grouplist" id="600">
			<left>0</left>
			<top>620</top>
			<width>1920</width>
			<height>2000</height>
			<orientation>vertical</orientation>
			<itemgap>6</itemgap>
			<scrolltime tween="cubic" easing="out">300</scrolltime>
			<onup>200</onup>
			<animation effect="slide" start="0,0" end="0,-180" time="320" tween="cubic" easing="out" condition="ControlGroup(600).HasFocus">Conditional</animation>
			<control type="group" id="1300">
				<height>74</height>
				<visible>{is_tv}</visible>
				<visible allowhiddenfocus="{is_tv}">!Control.HasFocus(1120)</visible>
				<animation effect="fade" start="0" end="100" time="200">Visible</animation>
				<control type="list" id="300">
					<left>72</left>
					<top>4</top>
					<width>1848</width>
					<height>66</height>
					<orientation>horizontal</orientation>
					<onup>200</onup>
					<ondown>1310</ondown>
					<scrolltime tween="cubic" easing="out">200</scrolltime>
					<itemlayout width="214" height="66">
						<control type="label">
							<left>18</left>
							<top>4</top>
							<width>196</width>
							<height>56</height>
							<align>center</align>
							<aligny>center</aligny>
							<font>nc_nav</font>
							<textcolor>nc_dim</textcolor>
							<label>$INFO[ListItem.Label]</label>
						</control>
						<control type="image">
							<left>18</left>
							<top>4</top>
							<width>196</width>
							<height>56</height>
							<texture border="28" colordiffuse="1FFFFFFF">nc/pill.png</texture>
							<visible>String.IsEqual(ListItem.Season,Container(300).ListItem.Season)</visible>
						</control>
					</itemlayout>
					<focusedlayout width="214" height="66">
						<control type="image">
							<left>18</left>
							<top>4</top>
							<width>196</width>
							<height>56</height>
							<texture border="28" colordiffuse="$VAR[NC_SeasonPillColor]">nc/pill.png</texture>
						</control>
						<control type="label">
							<left>18</left>
							<top>4</top>
							<width>196</width>
							<height>56</height>
							<align>center</align>
							<aligny>center</aligny>
							<font>nc_nav_bold</font>
							<textcolor>$VAR[NC_SeasonTextColor]</textcolor>
							<label>$INFO[ListItem.Label]</label>
						</control>
					</focusedlayout>
					<content>{tmdb('seasons', 'tv', f'&amp;tmdb_id=$INFO[{tid}]')}</content>
				</control>
			</control>
			<control type="group" id="1310">
				<height>330</height>
				<visible>{is_tv} + !String.IsEmpty(Container(300).ListItem.Season)</visible>
				<visible allowhiddenfocus="{is_tv} + !String.IsEmpty(Container(300).ListItem.Season)">!Control.HasFocus(1120)</visible>
				<animation effect="fade" start="0" end="100" time="200">Visible</animation>
				<control type="fixedlist" id="310">
					<left>72</left>
					<top>0</top>
					<width>1848</width>
					<height>330</height>
					<orientation>horizontal</orientation>
					<onup>1300</onup>
					<ondown>11120</ondown>
					<focusposition>0</focusposition>
					<movement>0</movement>
					<scrolltime tween="cubic" easing="out">260</scrolltime>
					<itemlayout width="424" height="330">
						<include content="NC_EpisodeTile"><param name="focused" value="false" /></include>
					</itemlayout>
					<focusedlayout width="424" height="330">
						<include content="NC_EpisodeTile"><param name="focused" value="true" /></include>
					</focusedlayout>
					<onclick>{ep_click}</onclick>
					<content target="videos">{tmdb('episodes', 'tv', f'&amp;tmdb_id=$INFO[{tid}]&amp;season=$INFO[Container(300).ListItem.Season]')}</content>
				</control>
			</control>
{more_like}		</control>
	</controls>
</window>
'''


def details_includes():
    return '''	<variable name="NC_PlayLabel">
		<value condition="String.IsEqual(Window(Home).Property(nc.d.type),movie)">Play</value>
		<value condition="Skin.HasSetting(nc.trakt) + Integer.IsGreater(Container(51).NumItems,0)">Continue  S$INFO[Container(51).ListItem.Season]:E$INFO[Container(51).ListItem.Episode]</value>
		<value>Play  S1:E1</value>
	</variable>
	<variable name="NC_SeasonPillColor">
		<value condition="Control.HasFocus(300)">FFF5F5F5</value>
		<value>1FFFFFFF</value>
	</variable>
	<variable name="NC_SeasonTextColor">
		<value condition="Control.HasFocus(300)">FF0A0A0B</value>
		<value>nc_text</value>
	</variable>
	<include name="NC_EpisodeTile">
		<param name="focused">false</param>
		<definition>
			<control type="group">
				<left>18</left>
				<top>7</top>
				<animation effect="zoom" start="100" end="105" center="192,108" time="220" tween="cubic" easing="out" condition="$PARAM[focused] + Control.HasFocus(310)">Conditional</animation>
				<control type="image">
					<width>384</width>
					<height>216</height>
					<texture border="12" colordiffuse="nc_tile">nc/rounded.png</texture>
				</control>
				<control type="image">
					<width>384</width>
					<height>216</height>
					<aspectratio>scale</aspectratio>
					<fadetime>200</fadetime>
					<texture background="true" diffuse="nc/mask_tile.png">$VAR[NC_TileArt]</texture>
				</control>
				<control type="image">
					<left>156</left>
					<top>72</top>
					<width>72</width>
					<height>72</height>
					<texture colordiffuse="C0000000">nc/mask_round.png</texture>
					<visible>$PARAM[focused] + Control.HasFocus(310)</visible>
				</control>
				<control type="image">
					<left>176</left>
					<top>92</top>
					<width>32</width>
					<height>32</height>
					<texture colordiffuse="nc_text">nc/icon_play.png</texture>
					<visible>$PARAM[focused] + Control.HasFocus(310)</visible>
				</control>
				<control type="progress">
					<left>14</left>
					<top>200</top>
					<width>356</width>
					<height>5</height>
					<texturebg colordiffuse="66FFFFFF">colors/white.png</texturebg>
					<midtexture colordiffuse="nc_accent">colors/white.png</midtexture>
					<info>ListItem.PercentPlayed</info>
					<visible>Integer.IsGreater(ListItem.PercentPlayed,0)</visible>
				</control>
				<control type="image">
					<left>-5</left>
					<top>-5</top>
					<width>394</width>
					<height>226</height>
					<texture border="14" colordiffuse="white">nc/outline.png</texture>
					<visible>$PARAM[focused] + Control.HasFocus(310)</visible>
				</control>
				<control type="label">
					<top>228</top>
					<width>384</width>
					<height>34</height>
					<font>nc_ep_title</font>
					<textcolor>nc_text</textcolor>
					<label>$INFO[ListItem.Episode,,. ]$INFO[ListItem.Title]</label>
				</control>
				<control type="textbox">
					<top>264</top>
					<width>384</width>
					<height>56</height>
					<font>nc_small</font>
					<textcolor>nc_dim</textcolor>
					<label>$INFO[ListItem.Duration(mins),,m  ·  ]$INFO[ListItem.Plot]</label>
				</control>
			</control>
		</definition>
	</include>
'''


# --------------------------------------------------------------------------------------------
# Welcome / setup dialog
# --------------------------------------------------------------------------------------------

def welcome_xml():
    def btn(bid, label, label2, actions):
        acts = ''.join(f'\n\t\t\t\t\t<onclick>{a}</onclick>' for a in actions)
        return f'''				<control type="button" id="{bid}">
					<width>860</width>
					<height>76</height>
					<textoffsetx>32</textoffsetx>
					<aligny>center</aligny>
					<font>nc_button</font>
					<textcolor>nc_text</textcolor>
					<focusedcolor>FF0A0A0B</focusedcolor>
					<label>{label}</label>
					<label2>{label2}</label2>
					<texturefocus border="12" colordiffuse="FFF5F5F5">nc/rounded.png</texturefocus>
					<texturenofocus border="12" colordiffuse="14FFFFFF">nc/rounded.png</texturenofocus>{acts}
				</control>
'''
    mv = f'Addon.SettingStr({TMDBH},default_player_movies)'
    ep = f'Addon.SettingStr({TMDBH},default_player_episodes)'
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- Nocturne first-run setup. Generated by tools/build_xml.py -->
<window type="dialog" id="1152">
	<defaultcontrol always="true">1201</defaultcontrol>
	<onunload>Skin.SetBool(nc.welcomed)</onunload>
	<controls>
		<control type="image">
			<include>FullScreenDimensions</include>
			<texture colordiffuse="D9000000">colors/white.png</texture>
			<animation effect="fade" start="0" end="100" time="250">WindowOpen</animation>
		</control>
		<control type="group">
			<left>460</left>
			<top>110</top>
			<animation effect="fade" start="0" end="100" time="300">WindowOpen</animation>
			<animation effect="slide" start="0,40" end="0,0" time="300" tween="cubic" easing="out">WindowOpen</animation>
			<animation effect="fade" start="100" end="0" time="200">WindowClose</animation>
			<control type="image">
				<width>1000</width>
				<height>860</height>
				<texture border="20" colordiffuse="FF161618">nc/rounded_lg.png</texture>
			</control>
			<control type="image">
				<left>70</left>
				<top>60</top>
				<width>64</width>
				<height>64</height>
				<texture>nc/brand_mark.png</texture>
			</control>
			<control type="label">
				<left>150</left>
				<top>60</top>
				<width>780</width>
				<height>64</height>
				<aligny>center</aligny>
				<font>nc_section</font>
				<textcolor>nc_text</textcolor>
				<label>Welcome to Nocturne</label>
			</control>
			<control type="textbox">
				<left>70</left>
				<top>150</top>
				<width>860</width>
				<height>270</height>
				<font>nc_plot</font>
				<textcolor>nc_dim</textcolor>
				<label>Choose which of your add-ons should play movies and TV. Once a default is set, selecting a title starts it straight away – no menus.[CR][CR][B][COLOR nc_text]For best quality:[/COLOR][/B] open that add-on's own settings and turn on [B]Auto-play[/B], sort sources by [B]quality[/B] and allow [B]4K[/B] if your TV and device support it.</label>
			</control>
			<control type="grouplist" id="1200">
				<left>70</left>
				<top>446</top>
				<width>860</width>
				<height>356</height>
				<itemgap>14</itemgap>
				<orientation>vertical</orientation>
{btn(1201, 'Choose movie player', f'$VAR[NC_PlayerSet_movies]', [f'RunScript({TMDBH},set_defaultplayer=movie)'])}{btn(1202, 'Choose TV player', f'$VAR[NC_PlayerSet_episodes]', [f'RunScript({TMDBH},set_defaultplayer=tv)'])}{btn(1203, 'TMDb Helper settings (Trakt, players)', '', [f'Addon.OpenSettings({TMDBH})'])}{btn(1204, 'Done', '', ['Skin.SetBool(nc.welcomed)', 'Close'])}			</control>
		</control>
	</controls>
</window>
'''


def player_vars():
    out = ''
    for key in ('movies', 'episodes'):
        s = f'Addon.SettingStr({TMDBH},default_player_{key})'
        out += f'''	<variable name="NC_PlayerSet_{key}">
		<value condition="!String.IsEmpty({s})">Set</value>
		<value>Not set</value>
	</variable>
'''
    out += '''	<variable name="NC_UpNextSecs">
		<value condition="String.IsEmpty(Skin.String(nc.upnext_secs))">30 seconds</value>
		<value>$INFO[Skin.String(nc.upnext_secs)] seconds</value>
	</variable>
'''
    return out


PLAY_RE = re.compile(r'(\t*)<onclick( condition="[^"]*")?>RunScript\(plugin\.video\.themoviedb\.helper,play=([^<]*)\)</onclick>')


def add_play_context(body):
    """Before every TMDb Helper play, note what is being played for Nocturne Helper.

    Nocturne Helper (service.nocturne) reads Window(Home).Property(nc.ctx) when the video
    starts, so it knows the show, season and episode for the next-episode card.
    """
    def repl(m):
        indent, cond, args = m.group(1), m.group(2) or '', m.group(3)
        params = dict(a.split('=', 1) for a in args.split(',') if '=' in a)
        params['play'] = args.split(',')[0]
        ctx = '|'.join([params['play'], params.get('tmdb_id', ''), params.get('season', ''), params.get('episode', '')])
        return f'{indent}<onclick{cond}>SetProperty(nc.ctx,{ctx},home)</onclick>\n{m.group(0)}'
    return PLAY_RE.sub(repl, body)


def main():
    files = {
        'Includes_Nocturne.xml': includes_xml(),
        'Home.xml': home_xml(),
        'Custom_1150_NocturneDetails.xml': details_xml(),
        'Custom_1152_NocturneWelcome.xml': welcome_xml(),
    }
    vars_xml = home_vars().replace('</includes>\n', details_includes() + player_vars() + '</includes>\n')
    files['Includes_NocturneVars.xml'] = vars_xml
    for name, body in files.items():
        body = add_play_context(body)
        with open(os.path.join(XML, name), 'w', encoding='utf-8') as f:
            f.write(body)
        print(f'wrote {name} ({body.count(chr(10))} lines)')


if __name__ == '__main__':
    main()
