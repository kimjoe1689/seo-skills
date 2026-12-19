# -*- coding: utf-8 -*-
"""Site model: content validation, release ledger (real publish dates), tags, FAQ, media facts and page list."""
import datetime as _dt
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from statistics import median
from urllib.parse import quote

from . import copy as C

TWO_LEVEL = {'com.cn', 'net.cn', 'org.cn', 'gov.cn', 'edu.cn', 'ac.cn', 'com.hk', 'com.tw', 'co.uk', 'co.jp', 'com.au'}


def han(s):
    return len(re.findall(r'[一-鿿]', s or ''))


def root_domain(host):
    parts = host.lower().strip('.').split('.')
    n = 3 if '.'.join(parts[-2:]) in TWO_LEVEL else 2
    return '.'.join(parts[-n:])


def iso_duration(sec):
    s = int(round(sec or 0))
    if s <= 0:
        return None
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return 'PT' + ('%dH' % h if h else '') + ('%dM' % m if m else '') + ('%dS' % s if s or not (h or m) else '')


def media_facts(path):
    """duration (seconds), width, height of an mp4: ffprobe when installed, else the mp4 box parser."""
    try:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                            'stream=width,height:format=duration', '-of', 'json', str(path)],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            j = json.loads(r.stdout)
            st = (j.get('streams') or [{}])[0]
            return float(j['format']['duration']), int(st.get('width') or 0), int(st.get('height') or 0)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        pass
    import media_manifest  # sibling module (scripts/ is on sys.path)
    info = media_manifest.mp4_info(path)
    return info['duration'], info['width'], info['height']


def image_dims(path):
    import media_manifest
    try:
        r = media_manifest.image_size(path)
        w, h = r[-2], r[-1]
        if w and h:
            return w, h
    except Exception:
        pass
    return 720, 960


class SiteModel:
    def __init__(self, content, tp, assets, *, ledger=None, release=None, today=None, root=None, tongji=None, hero=None):
        self.ct = content
        self.type = tp
        self.assets = Path(assets)
        self.today = today or _dt.date.today().isoformat()
        self.errors = []
        self.line = content['line']
        # the operator's own keyword line / brand: exempt from the suggestive-word list (C.SUGGESTIVE)
        self.fields = []
        for f in re.split(r'[|,，]\s*', self.line):
            f = f.strip()
            if f and f not in self.fields:
                self.fields.append(f)
        self.name = content['name']
        # the operator's own keyword line / brand (and each of its segments): exempt from C.SUGGESTIVE
        self.brand = tuple(x for x in [content.get('home_title'), self.line, content.get('theme'), self.name] + self.fields
                           + (content.get('home_title') or '').split('-') if x and len(x.strip()) >= 2)
        self.host = content['domain'].lower()
        self.root = (root or root_domain(self.host)).lower()
        self.email = 'contact@' + self.root
        self.positioning = content.get('positioning') or C.DEFAULT_POSITIONING[tp]
        if self.positioning not in C.POSITIONING:
            self.errors.append('positioning 只能是 %s' % '/'.join(C.POSITIONING))
            self.positioning = C.DEFAULT_POSITIONING[tp]
        self.tongji = tongji
        self.hero_media = hero  # manifest entry or None
        self.ledger_path = Path(ledger) if ledger else None
        self.ledger = json.loads(self.ledger_path.read_text(encoding='utf-8')) if self.ledger_path and self.ledger_path.exists() else {'items': {}}
        self._load(release)

    # ---------------------------------------------------------------- content
    def _load(self, release):
        ct, E = self.ct, self.errors
        for k in ('line', 'name', 'domain', 'desc', 'intro', 'channels'):
            if not ct.get(k):
                E.append('缺少字段 ' + k)
        if not ct.get('desc', '').startswith(self.line):
            E.append('desc 必须以完整原行开头')
        hits = C.scan(json.dumps({k: v for k, v in ct.items() if k not in ('channels',)}, ensure_ascii=False), self.brand)
        chans, ids, titles = [], set(), set()
        for ch in ct.get('channels') or []:
            if not re.fullmatch(r'[a-z0-9-]+', ch.get('slug', '')):
                E.append('频道 slug 需为小写字母数字横线: %s' % ch.get('slug'))
            items = []
            for it in ch.get('items') or []:
                t = it.get('title', '?')
                for k in ('id', 'title', 'cover', 'summary', 'body'):
                    if not it.get(k):
                        E.append('「%s」缺少 %s' % (t, k))
                if not re.fullmatch(r'[a-z0-9-]+', it.get('id', '')):
                    E.append('「%s」id 需为小写字母数字横线' % t)
                if it.get('id') in ids:
                    E.append('id 重复 ' + it.get('id', ''))
                if t in titles:
                    E.append('标题重复 ' + t)
                ids.add(it.get('id'))
                titles.add(t)
                if han(it.get('body')) < 380:
                    E.append('「%s」正文汉字 %d < 380' % (t, han(it.get('body'))))
                for part in [it.get('title'), it.get('summary'), it.get('body'), it.get('tip')] + list(it.get('hl') or []) + [e.get('text') for e in (it.get('episodes') or it.get('chapters') or [])]:
                    hits += C.scan(part or '', self.brand)
                d = dict(it, channel=ch['name'], cslug=ch['slug'], href='/%s/%s/' % (self.type, it.get('id')))
                cov = self.assets / it.get('cover', '')
                if not cov.is_file():
                    E.append('封面不存在 ' + it.get('cover', ''))
                d['img'] = '/img/%s%s' % (it.get('img_name') or it.get('id'), cov.suffix.lower() or '.jpg')  # img_name: new URL when a cover is replaced (browsers cache /img immutable)
                d['iw'], d['ih'] = image_dims(cov) if cov.is_file() else (720, 960)
                subs = []
                if self.type in ('video', 'drama') and it.get('media'):  # drama: optional per-work trailer, so the work page does not reuse episode 1
                    d['media_src'] = it['media']
                if self.type == 'drama':
                    eps = it.get('episodes') or []
                    if len(eps) < 4:
                        E.append('「%s」分集 %d < 4' % (t, len(eps)))
                    for i, e in enumerate(eps):
                        subs.append(dict(url='/drama/%s/episode/chapter-%02d/' % (it['id'], i + 1), label=e.get('label') or '第%d集' % (i + 1),
                                         text=e.get('text') or it.get('summary'), media_src=e.get('media')))
                        if e.get('poster'):  # this episode's own still, so episode pages do not all repeat the work cover
                            pp = self.assets / e['poster']
                            if not pp.is_file():
                                E.append('分集封面不存在 ' + e['poster'])
                            subs[-1].update(poster_src=e['poster'], img='/img/%s-e%d%s' % (it['id'], i + 1, pp.suffix.lower() or '.jpg'))
                if self.type == 'comic':
                    chs = it.get('chapters') or []
                    if len(chs) < 4:
                        E.append('「%s」章节 %d < 4' % (t, len(chs)))
                    for i, e in enumerate(chs):
                        pages = []
                        for j, p in enumerate(e.get('pages') or []):
                            pp = self.assets / p
                            if not pp.is_file():
                                E.append('页面图片不存在 ' + p)
                            w, h = image_dims(pp) if pp.is_file() else (600, 800)
                            pages.append(dict(src=p, url='/img/%s-%d-%d%s' % (it['id'], i + 1, j + 1, pp.suffix.lower()), w=w, h=h))
                        subs.append(dict(url='/comic/%s/chapter/chapter-%d/' % (it['id'], i + 1), label=e.get('label') or '第%d话' % (i + 1),
                                         text=e.get('text') or it.get('summary'), pages=pages))
                d['subs'] = subs
                for m in [d.get('media_src')] + [s.get('media_src') for s in subs]:
                    if m and not (self.assets / m).is_file():
                        E.append('媒体不存在 ' + m)
                items.append(d)
            chans.append(dict(name=ch['name'], slug=ch['slug'], desc=ch.get('desc', ''), items=items))
        for w, ctx in hits:
            E.append('穿帮/违规文案「%s」: …%s…' % (w, ctx))
        self._release(chans, release)

    def _release(self, chans, release):
        """Only items already published (ledger) plus up to `release` new ones go out; first release keeps gate minimums."""
        led = self.ledger['items']
        have = {it['id'] for ch in chans for it in ch['items'] if it['id'] in led}
        new = []
        rounds = max([len(ch['items']) for ch in chans] or [0])
        for r in range(rounds):  # round-robin over channels so every channel grows
            for ch in chans:
                if r < len(ch['items']) and ch['items'][r]['id'] not in have:
                    new.append(ch['items'][r]['id'])
        if release is not None:
            need = set()
            for ch in chans:  # every channel must keep >= 4 published items
                pub = [it['id'] for it in ch['items'] if it['id'] in have]
                need |= set([i['id'] for i in ch['items'] if i['id'] not in have][:max(0, 4 - len(pub))])
            take = [i for i in new if i in need]
            for i in new:
                if len(take) >= max(release, len(need)):
                    break
                if i not in take:
                    take.append(i)
            if len(have) + len(take) < 16:
                take += [i for i in new if i not in take][:16 - len(have) - len(take)]
            new = take
        keep = have | set(new)
        self.held = sum(1 for ch in chans for it in ch['items'] if it['id'] not in keep)
        self.chans = []
        for ch in chans:
            its = [it for it in ch['items'] if it['id'] in keep]
            if len(its) < 4:
                self.errors.append('频道「%s」可发布 %d 条 < 4' % (ch['name'], len(its)))
            self.chans.append(dict(ch, items=its))
        self.items = [it for ch in self.chans for it in ch['items']]
        if len(self.items) < 16:
            self.errors.append('全站可发布内容 %d < 16' % len(self.items))
        if len(self.chans) < 4:
            self.errors.append('频道数 %d < 4' % len(self.chans))

    # ---------------------------------------------------------------- derived facts
    def prepare(self):
        """Media durations, genres, dates, tags, faq. Call after validation passed."""
        durs = []
        for it in self.items:
            for s in it['subs']:
                if s.get('media_src'):
                    d, w, h = media_facts(self.assets / s['media_src'])
                    s['dur'], s['vw'], s['vh'] = d, w, h
                    s['media'] = '/media/%s' % os.path.basename(s['media_src'])
                    if not d:
                        self.errors.append('读不到视频时长 %s' % s['media_src'])
            if it.get('media_src'):
                d, w, h = media_facts(self.assets / it['media_src'])
                it['dur'], it['vw'], it['vh'] = d, w, h
                it['media'] = '/media/%s' % os.path.basename(it['media_src'])
                if not d:
                    self.errors.append('读不到视频时长 %s' % it['media_src'])
            elif it['subs'] and it['subs'][0].get('dur'):
                it['dur'], it['vw'], it['vh'] = it['subs'][0]['dur'], it['subs'][0]['vw'], it['subs'][0]['vh']
            if it.get('dur'):
                durs.append(it['dur'])
                it['res'] = '%dp' % min(it['vw'] or 720, it['vh'] or 720) if (it.get('vw') and it.get('vh')) else '720p'
        if self.hero_media:
            hv = self.hero_media['hero_video']
            if not hv.get('duration'):
                p = Path(hv['src'])
                hv['duration'] = media_facts(p)[0] if p.is_file() else None
        self.dur = int(round(median(durs))) if durs else 10
        forced = [g for g in (self.ct.get('genres') or []) if g in C.GENRES[self.positioning]]
        if self.ct.get('genres') and len(forced) != len(self.ct['genres']):
            self.errors.append('genres 只能取 %s 的题材' % '/'.join(C.GENRES[self.positioning]))
        self.genres, assign = C.assign_genres(self.items, self.positioning, self.host, forced=forced or None)
        for it, g in zip(self.items, assign):
            it['genres'] = g
        # real publish dates from the ledger
        led = self.ledger['items']
        for it in self.items:
            sha = hashlib.sha1(json.dumps({k: it.get(k) for k in ('title', 'summary', 'body', 'tags', 'episodes', 'chapters', 'media')},
                                          ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]
            e = led.get(it['id'])
            if not e:
                e = led[it['id']] = {'published': self.today, 'modified': self.today, 'sha': sha}
            elif e['sha'] != sha:
                e['modified'], e['sha'] = self.today, sha
            it['published'], it['modified'] = e['published'], e['modified']
        self.by_date = sorted(self.items, key=lambda x: (x['published'], x['id']), reverse=True)
        # tags: line fields + genres
        self.tags = {}
        for f in self.fields:
            its = [it for it in self.items if f in (it.get('tags') or [])]
            self.tags[f] = its if len(its) >= 4 else list(self.items)
        for g in self.genres:
            self.tags[g] = [it for it in self.items if g in it['genres']]
        self.genres = [g for g in self.genres if len(self.tags[g]) >= 4]
        for it in self.items:  # drop links to genres that did not reach 4 works
            it['genres'] = [g for g in it['genres'] if g in self.genres]
            if not it['genres'] and self.genres:
                sc = C.genre_scores(it, self.positioning)
                g = max(self.genres, key=lambda x: sc[x])
                it['genres'] = [g]
                self.tags[g].append(it)
        for g in list(self.tags):
            if g not in self.fields and g not in self.genres:
                del self.tags[g]
        if len(self.genres) < 3:
            self.errors.append('题材标签只有 %d 个（需 3–5 个，每个至少 4 部作品）' % len(self.genres))
        self.keywords = C.keywords(self.fields, self.genres, self.positioning, self.host)
        info = dict(domain=self.host, name=self.name, positioning=self.positioning, chan_names=[c['name'] for c in self.chans],
                    genres=self.genres, n=len(self.items), email=self.email, dur=self.dur, type=self.type,
                    eps=min(len(it['subs']) for it in self.items) if self.type != 'video' else 1)
        self.guide_title, self.guide_qa = C.guide(dict(info, line=self.line))
        own = self.ct.get('faq')
        if own:  # site-written FAQ: 5-7 entries, the first must say truthfully what the content is
            self.faq = [(str(x.get('q', '')).strip(), str(x.get('a', '')).strip()) for x in own]
            if not 5 <= len(self.faq) <= 7 or not all(q and a for q, a in self.faq):
                self.errors.append('content.json 的 faq 需 5–7 条且问答都不为空')
        else:
            self.faq = C.faq(info)
        for it in self.items:
            ph, notes = C.item_notes(info, it)
            it['plot_head'], it['notes'] = C.item_heads(info, it, ph, notes)
            it['dek'] = C.lead(info, it)
            for w, ctx in C.scan(it['dek'], self.brand):
                self.errors.append('%s 导语命中黑名单「%s」' % (it['title'], w))
        for q, a in self.faq:
            for w, ctx in C.scan(q + a, self.brand):
                self.errors.append('FAQ 命中黑名单「%s」' % w)
        self.info = info

    def save_ledger(self):
        if self.ledger_path:
            self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.ledger_path.with_suffix('.tmp')
            tmp.write_text(json.dumps(self.ledger, ensure_ascii=False, indent=1, sort_keys=True), encoding='utf-8', newline='\n')
            os.replace(tmp, self.ledger_path)

    # ---------------------------------------------------------------- urls & seo helpers
    def abs(self, u):
        return 'https://%s%s' % (self.host, u)

    @staticmethod
    def u_tag(t):
        return '/tag/%s/' % quote(t, safe='')

    @staticmethod
    def u_ch(slug):
        return '/channel/%s/' % slug

    def related_search(self):
        out, seen = [], set()
        for t in self.fields + self.genres:
            if t not in seen:
                out.append((t, self.u_tag(t)))
                seen.add(t)
        for ch in self.chans:
            if ch['name'] not in seen:
                out.append((ch['name'], self.u_ch(ch['slug'])))
                seen.add(ch['name'])
        return out

    def main_nav(self):
        nav = [(self.fields[0], self.u_tag(self.fields[0]))]
        nav += [(c['name'], self.u_ch(c['slug'])) for c in self.chans[:2]]
        nav.append(('常见问题', '/faq/'))
        return nav

    def ld_video(self, name, desc, poster, media, dur, date):
        o = {'@context': 'https://schema.org', '@type': 'VideoObject', 'name': name, 'description': desc,
             'thumbnailUrl': [self.abs(poster)], 'uploadDate': date, 'contentUrl': self.abs(media), 'inLanguage': 'zh-CN'}
        d = iso_duration(dur)
        if d:
            o['duration'] = d
        return o

    def ld_crumbs(self, trail):
        return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
                'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': self.abs(u)} for i, (n, u) in enumerate(trail)]}

    # ---------------------------------------------------------------- files
    def copy_media(self, out):
        out = Path(out)
        (out / 'img').mkdir(parents=True, exist_ok=True)
        for it in self.items:
            shutil.copyfile(self.assets / it['cover'], out / it['img'].lstrip('/'))
            if it.get('media_src'):
                (out / 'media').mkdir(exist_ok=True)
                shutil.copyfile(self.assets / it['media_src'], out / it['media'].lstrip('/'))
            for s in it['subs']:
                if s.get('poster_src'):
                    shutil.copyfile(self.assets / s['poster_src'], out / s['img'].lstrip('/'))
                if s.get('media_src'):
                    (out / 'media').mkdir(exist_ok=True)
                    shutil.copyfile(self.assets / s['media_src'], out / s['media'].lstrip('/'))
                for p in s.get('pages') or []:
                    shutil.copyfile(self.assets / p['src'], out / p['url'].lstrip('/'))
        if self.hero_media:
            (out / 'assets' / 'media').mkdir(parents=True, exist_ok=True)
            for e in [self.hero_media['hero_video'], self.hero_media['poster']] + self.hero_media.get('covers', []):
                src = Path(e['src'])
                if not src.is_file() or src.stat().st_size == 0:
                    raise SystemExit('素材缺失或为空: %s' % src)
                shutil.copyfile(src, out / e['file'])

    def hero(self):
        """(video_url, poster_url, w, h, duration, label) for the home hero."""
        if self.hero_media:
            hv, po = self.hero_media['hero_video'], self.hero_media['poster']
            return dict(video='/' + hv['file'], poster='/' + po['file'], w=hv.get('width') or 1280, h=hv.get('height') or 720,
                        dur=hv.get('duration'), label=self.name + '首屏预告')
        it = next((x for x in self.by_date if x.get('media')), None)
        if it:
            return dict(video=it['media'], poster=it['img'], w=it.get('vw') or 1280, h=it.get('vh') or 720, dur=it.get('dur'), label=it['title'])
        # drama: the works carry media only on their episodes -> the first episode of the newest work is the home player
        it = next((x for x in self.by_date if x['subs'] and x['subs'][0].get('media')), None)
        if it:
            e = it['subs'][0]
            return dict(video=e['media'], poster=it['img'], w=e.get('vw') or 1280, h=e.get('vh') or 720, dur=e.get('dur'),
                        label='%s %s' % (it['title'], e['label']), href=e['url'])
        return None
