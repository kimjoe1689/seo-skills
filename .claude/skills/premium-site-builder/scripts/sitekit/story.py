# -*- coding: utf-8 -*-
"""Plot synopses that differ by genre and by site, not by swapped names.

The old banks were four fixed sentences per arc with a name and a place filled in, so the same story appeared on
dozens of sites. Here a synopsis is assembled from independent parts:

  family (genre)   -> role, want, spark (inciting event), block, turn, climax, ending, audience
  flavor (site)    -> extra roles / sparks / craft notes from the site's real theme (动作, 科幻, 港片, 日韩, 欧美,
                      动漫, AI 脑洞, 漫画, 战争, 悬疑 …), read from its keyword line
  perspective      -> how the story is told (倒叙, 双线, 旁观者旁白, 一夜之间 …)
  sentence frames  -> several syntaxes per paragraph

Every part is drawn least-used-first across the whole run, and `Composer.make()` rejects a draft whose 4-gram
Jaccard similarity to any earlier synopsis (names/places/props masked) is above the threshold, so cross-site
copies cannot slip through. `similarity_report()` is the stand-alone gate.
"""
import hashlib
import random
import re

from .story_banks import *  # noqa: F401,F403  (banks live in story_banks.py)
from .story_banks import F, V, LINKS

# follow-ups that belong to one inciting event are never drawn on their own; role-bound wishes are retired
_LINKED = {x for v in LINKS.values() for x in v.values()}
_RETIRED = {'想把父亲留下的厂子撑过这个冬天'}
for _B in F.values():
    for _k in ('want', 'block', 'turn', 'climax', 'ending'):
        _B[_k] = [x for x in _B[_k] if x not in _LINKED and x not in _RETIRED]

COMBINING = re.compile(r'\{(\w+)\}')


COMIC_WORDS = [('配乐和留白', '留白'), ('道具组', '作者'), ('长镜头', '整页大图'), ('镜头', '画面'), ('配乐', '留白'), ('演员', '作者'), ('台词', '对白'), ('片中', '作品里'),
               ('片尾字幕前', '最后一话末尾'), ('片尾', '最后一话'), ('全片', '全作'), ('观众', '读者'), ('剧本', '脚本'), ('编剧', '作者'),
               ('这部片', '这部漫画'), ('哭戏', '哭的画面'), ('对手戏', '对手戏份'), ('音效设计', '拟声字'), ('环境声', '拟声字'), ('机位', '视角'),
               ('剪辑', '分镜'), ('拍得', '画得'), ('拍出', '画出'), ('表演', '人物塑造')]


def comicize(s):
    for a, b in COMIC_WORDS:
        s = s.replace(a, b)
    return s


def _h(*k):
    return int(hashlib.sha1('|'.join(str(x) for x in k).encode('utf-8')).hexdigest()[:12], 16)


def han(s):
    return len(re.findall(r'[一-鿿]', s or ''))


def flavors_of(text, tp):
    out = [k for k, v in FLAVOR.items() if re.search(v['match'], text or '')]
    if tp == 'comic' and 'comic' not in out:
        out.append('comic')
    return out


def shingles(text, mask=(), k=4):
    t = text
    for w in sorted({w for w in mask if w}, key=len, reverse=True):
        t = t.replace(w, '#')
    t = re.sub(r'[^一-鿿#A-Za-z0-9]', '', t)
    return {t[i:i + k] for i in range(max(0, len(t) - k + 1))}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / float(len(a | b))


class Composer:
    """Stateful across a whole batch so that parts are spread least-used-first and near-copies are refused."""

    def __init__(self, threshold=0.25, k=4):
        self.use = {}
        self.threshold = threshold
        self.k = k
        self.done = []  # (key, shingles)

    def pick(self, r, key, options):
        if not options:
            return ''
        lo = min(self.use.get((key, o), 0) for o in options)
        cand = [o for o in options if self.use.get((key, o), 0) == lo]
        o = r.choice(cand)
        self.use[(key, o)] = self.use.get((key, o), 0) + 1
        return o

    def _unpick(self, used):
        for key, o in used:
            self.use[(key, o)] -= 1

    # ------------------------------------------------------------------
    def make(self, key, genre, positioning, flavors, place, time, light, props, tp, title=''):
        """Return dict(summary, body, beats=[4 short episode lines], names) for one work."""
        best = None
        for attempt in range(40):
            r = random.Random(_h(key, 'story', attempt))
            used_before = dict(self.use)
            d = self._draft(r, genre, positioning, flavors, place, time, light, props, tp)
            if tp == 'comic':  # a comic is read, not watched: no camera/score/actor wording
                for x in ('summary', 'body'):
                    d[x] = comicize(d[x])
                d['beats'] = [comicize(b) for b in d['beats']]
            sh = shingles(d['summary'] + d['body'], mask=d['mask'], k=self.k)
            worst = max((jaccard(sh, s) for _, s in self.done), default=0.0)
            if worst <= self.threshold:
                self.done.append((key, sh))
                d['max_sim'] = worst
                return d
            if best is None or worst < best[0]:
                best = (worst, d, sh)
            self.use = used_before  # roll back the counters of the refused draft
        raise SystemExit('简介去重失败：%s 最接近的已有简介相似度 %.2f > %.2f' % (key, best[0], self.threshold))

    def _draft(self, r, genre, positioning, flavors, place, time, light, props, tp):
        pp = list(props) + ['旧照片', '钥匙', '笔记本']
        pp = list(dict.fromkeys(pp))
        r.shuffle(pp)
        n = r.choice(SUR) + r.choice(GIV)
        m = r.choice([x for x in MALE if x[0] != n[0]])
        f = r.choice(FRIEND)
        slots = dict(n=n, m=m, f=f, place=place, time=time, light=light, p0=pp[0], p1=pp[1], p2=pp[2], age=r.randint(24, 34) if genre not in ('青春校园', '校园青春') else r.randint(16, 18),
                     gnoun=GENRE_NOUN.get(positioning, '故事'))
        fill = lambda s: COMBINING.sub(lambda x: str(slots.get(x.group(1), x.group(0))), s)
        mask = [n, m, f, place, time, light, pp[0], pp[1], pp[2]]
        if positioning == 'vlog' or genre in V:
            return self._vlog(r, genre, slots, fill, mask)
        fam = GENRE_FAMILY.get(genre, 'romance')
        if isinstance(fam, tuple):
            fam = self.pick(r, ('fam', genre), list(fam))
        B = F[fam]
        fl = list(flavors) + ([GENRE_FLAVOR[genre]] if genre in GENRE_FLAVOR else [])
        own_roles = [x for k in fl for x in FLAVOR[k]['role']]
        own_sparks = [x for k in fl if fam in FLAVOR_FAMS.get(k, ()) for x in FLAVOR[k]['spark']]
        own_craft = [x for k in fl for x in FLAVOR[k]['craft']]
        g = lambda part, opts: fill(self.pick(r, (fam, part), opts))
        # the site's own theme (动作/科幻/港片/日韩…) supplies the role or the inciting event about a third of the time
        role = fill(self.pick(r, ('frole', tuple(fl)), own_roles)) if own_roles and r.random() < .34 else g('role', B['role'])
        spark = fill(self.pick(r, ('fspark', tuple(fl)), own_sparks)) if own_sparks and r.random() < .3 else g('spark', B['spark'])
        want, block, turn = g('want', B['want']), g('block', B['block']), g('turn', B['turn'])
        climax, ending, aud = g('climax', B['climax']), g('ending', B['ending']), g('aud', B['audience'])
        raw_spark = next((k for k in LINKS if fill(k) == spark), None)
        raw_block = next((k for k in LINKS if fill(k) == block), None)
        link = dict(LINKS.get(raw_block, {}), **LINKS.get(raw_spark, {}))
        if 'block' in link:
            block = fill(link['block'])
            link = dict(LINKS.get(link['block'], {}), **link)
        turn = fill(link['turn']) if 'turn' in link else turn
        climax = fill(link['climax']) if 'climax' in link else climax
        ending = fill(link['ending']) if 'ending' in link else ending
        mrole, sub, setd = g('mrole', B['mrole']), g('sub', B['sub']), g('setd', B['setd'])
        craft = g('craft', B['craft'])
        craft2 = fill(self.pick(r, ('fcraft', tuple(fl)), own_craft)) if own_craft else g('craft', [c for c in B['craft'] if fill(c) != craft])
        persp = fill(self.pick(r, 'persp', PERSPECTIVE))
        s = dict(slots, role=role, want=want, spark=spark, block=block, turn=turn, climax=climax, ending=ending, persp=persp,
                 craft=craft, craft2=craft2, mrole=mrole, sub=sub, setd=setd)
        fr = lambda key, frames: self.pick(r, key, frames).format(**s)
        inner = g('inner', INNER.get(fam, INNER['romance']))
        p1 = fr('P1', P1)
        p1 = p1 + inner + '。' if r.random() < .5 else p1
        cope = g('cope', COPE.get(fam, COPE['romance']))
        p2 = fr('P2', P2) + r.choice(['%s。', '接下来的日子里，%s。', '为此，%s。']) % cope
        paras = [p1, p2, fr('PR', PR), fr('P3', P3), fr('P4', P4), fr('P5', P5)]
        if inner not in p1:
            paras.insert(2, inner + '。')
        body = '\n\n'.join(paras)
        extra = [aud, fill(self.pick(r, 'struct', STRUCT)), fill(self.pick(r, 'prop', PROPLINE))]
        while han(body) < 410 and extra:
            body += '\n\n' + extra.pop(0) + '。'
        pool = [('craft', B['craft']), ('setd', B['setd']), ('inner', INNER.get(fam, INNER['romance'])), ('struct', STRUCT), ('prop', PROPLINE),
                ('cope', COPE.get(fam, COPE['romance'])), ('aud', B['audience'])]
        k = 0
        while han(body) < 400 and k < 30:
            key, opts = pool[k % len(pool)]
            x = fill(self.pick(r, (fam, 'pad', key), [o for o in opts if fill(o) not in body] or opts))
            if x not in body:
                body += ('\n\n' if k % 2 == 0 else '') + x + '。'
            k += 1
        summary = fr('SUM', SUM)
        beats = ['%s。' % spark, '偏偏%s。' % block, '%s。' % turn, '%s。%s。' % (climax, ending)]
        return dict(summary=summary, body=body, beats=beats, mask=mask, family=fam)

    def _vlog(self, r, genre, slots, fill, mask):
        B = V.get(genre) or V['生活日常']
        g = lambda part, opts: fill(self.pick(r, (genre, part), opts))
        gv = lambda part, opts: fill(self.pick(r, ('v', part), opts))
        vrole = gv('vrole', V_ROLE)
        slots = dict(slots, vrole=vrole)
        fill2 = lambda s: COMBINING.sub(lambda x: str(slots.get(x.group(1), x.group(0))), s)
        act = g('act', B['act'])
        cam = g('cam', B['cam'])
        cam2 = g('cam', [c for c in B['cam'] if fill(c) != cam])
        opening = fill2(self.pick(r, ('v', 'open'), V_OPEN))
        setting = fill2(self.pick(r, ('v', 'set'), V_SET))
        detail = gv('detail', V_DETAIL)
        detail2 = gv('detail', [x for x in V_DETAIL if fill(x) != detail])
        sound, thought, close, aud = gv('sound', V_SOUND), gv('thought', V_THOUGHT), gv('close', V_CLOSE), gv('aud', V_AUD)
        person, pace, color = gv('person', V_PERSON), gv('pace', V_PACE), gv('color', V_COLOR)
        act2 = g('act', [x for x in B['act'] if fill(x) != act])
        more = fill2(self.pick(r, ('v', 'act2'), V_ACT2)).replace('{act2}', act2)
        order = [['%s。%s。' % (opening, setting), person + '。'], ['这一期她%s。%s；%s。%s。' % (act, detail, detail2, more)],
                 ['拍法上，%s；%s。%s。' % (cam, cam2, color)], ['%s。%s。' % (sound, pace)], ['%s。%s。%s。' % (thought, close, aud)]]
        if r.random() < .5:  # sometimes the person comes after the activity
            order[0], order[1] = [order[0][0]], [order[1][0], order[0][1]]
        paras = [' '.join(x).replace('。 ', '。') for x in order]
        body = '\n\n'.join(paras)
        extra = [gv('vextra', V_EXTRA), gv('vextra', V_EXTRA), gv('sound', [x for x in V_SOUND if fill(x) != sound]), gv('pace', V_PACE)]
        extra += [gv('color', [x for x in V_COLOR if fill(x) != color]), gv('person', [x for x in V_PERSON if fill(x) != person]),
                  gv('thought', [x for x in V_THOUGHT if fill(x) != thought]), g('cam', B['cam']), gv('detail', V_DETAIL)]
        while han(body) < 400 and extra:
            x = extra.pop(0)
            if x not in body:
                body += '\n\n' + x + '。'
        summary = '%s%s的%s：%s。' % (vrole, slots['n'], slots['time'], act.split('，')[0])
        beats = [summary, '她%s。' % act, cam + '。', close + '。']
        return dict(summary=summary, body=body, beats=beats, mask=mask, family='vlog:' + genre)


def similarity_report(docs, k=4, threshold=0.25):
    """docs: list of (site, item_id, text, mask). Returns (max_pair, count_over, per-pair list over threshold)."""
    sh = [(s, i, shingles(t, mask=m, k=k)) for s, i, t, m in docs]
    over, best = [], (0.0, None, None)
    for a in range(len(sh)):
        for b in range(a + 1, len(sh)):
            j = jaccard(sh[a][2], sh[b][2])
            if j > best[0]:
                best = (j, sh[a][:2], sh[b][:2])
            if j > threshold:
                over.append((j, sh[a][:2], sh[b][:2]))
    return best, over
