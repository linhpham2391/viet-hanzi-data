#!/usr/bin/env python3
"""
Tạo dữ liệu cho app Hanzi Quest: assets/data/hsk1.json ... hsk6.json

Nguồn dữ liệu (đặt trong thư mục --src):
  hsk30/charlist.txt            https://github.com/elkmovie/hsk30            (MIT, Pleco)
  hanzi-writer-data/*.json      npm: hanzi-writer-data@2.0.1                 (Arphic Public License)
  dictionary.txt                https://github.com/skishore/makemeahanzi     (pinyin, nghĩa EN, cấu trúc)
  CVDICT.u8                     https://github.com/ph0ngp/CVDICT             (CC BY-SA 4.0, nghĩa tiếng Việt)
  hanvietData.js                npm: hanviet-pinyin-words                     (MIT, âm Hán Việt)
  tongyong-guifan-2013.txt      通用规范汉字表 8.105 chữ (trích từ Unicode Unihan, trường kTGH)

Đầu ra: data/hsk1..6.json, data/hsk7..10.json (HSK 7–9), data/ext*.json (chữ thông dụng mở rộng)
        và data/levels.js (danh sách cấp độ cho app).

Chạy:  python3 tools/build_data.py --src <thư mục nguồn> --out www/data
"""
import argparse
import json
import os
import re
import unicodedata
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from radicals import radical_info  # noqa: E402

CHUNK = 300  # mỗi cấp độ (thế giới) 300 chữ = 50 màn

# ---------------------------------------------------------------- pinyin utils
TONE_MARKS = {
    'ā': ('a', 1), 'á': ('a', 2), 'ǎ': ('a', 3), 'à': ('a', 4),
    'ē': ('e', 1), 'é': ('e', 2), 'ě': ('e', 3), 'è': ('e', 4),
    'ī': ('i', 1), 'í': ('i', 2), 'ǐ': ('i', 3), 'ì': ('i', 4),
    'ō': ('o', 1), 'ó': ('o', 2), 'ǒ': ('o', 3), 'ò': ('o', 4),
    'ū': ('u', 1), 'ú': ('u', 2), 'ǔ': ('u', 3), 'ù': ('u', 4),
    'ǖ': ('u:', 1), 'ǘ': ('u:', 2), 'ǚ': ('u:', 3), 'ǜ': ('u:', 4), 'ü': ('u:', 5),
    'ń': ('n', 2), 'ň': ('n', 3), 'ǹ': ('n', 4), 'ḿ': ('m', 2),
}


def to_numeric(py: str) -> str:
    """'xué' -> 'xue2', 'lǜ' -> 'lu:4', 'de' -> 'de5'"""
    tone = 5
    out = ''
    for ch in py.lower():
        if ch in TONE_MARKS:
            base, t = TONE_MARKS[ch]
            out += base
            if t != 5:
                tone = t
        else:
            out += ch
    return f'{out}{tone}'


# ---------------------------------------------------------------- stroke types
def stroke_kind(median):
    """Phân loại thô 1 nét theo median (toạ độ makemeahanzi: y hướng lên)."""
    (x0, y0), (x1, y1) = median[0], median[-1]
    dx, dy = x1 - x0, y1 - y0
    length = (dx * dx + dy * dy) ** 0.5
    if length < 90:
        return 'dot'
    if abs(dx) > 2 * abs(dy) and dx > 0:
        return 'heng'      # ngang
    if abs(dy) > 2 * abs(dx) and dy < 0:
        return 'shu'       # sổ
    if dx < 0 and dy < 0:
        return 'pie'       # phẩy
    if dx > 0 and dy < 0:
        return 'na'        # mác
    return 'other'


def center_x(median):
    return sum(p[0] for p in median) / len(median)


# Quy tắc (id phải khớp với lib/data/rules.dart)
def detect_rule(decomp: str, medians) -> str:
    op = decomp[0] if decomp else ''
    if op == '⿰':
        return 'left_right'
    if op == '⿱':
        return 'top_bottom'
    if op == '⿴':
        return 'close_door'
    if op in '⿵⿸⿹':
        return 'outside_inside'
    if op == '⿺':
        comp = decomp[1] if len(decomp) > 1 else ''
        return 'zou_last' if comp in '辶廴' else 'outside_inside'
    if op == '⿶':
        return 'inside_first'
    if op == '⿷':
        return 'outside_inside'
    # Chữ đơn / chồng nét: xét các nét đầu
    kinds = [stroke_kind(m) for m in medians]
    n = len(kinds)
    if n >= 3 and kinds[0] == 'shu' and abs(center_x(medians[0]) - 512) < 110:
        xs = [center_x(m) for m in medians[1:]]
        if min(xs) < 450 and max(xs) > 570:
            return 'middle_first'
    if n >= 2 and kinds[0] == 'pie' and 'na' in kinds[1:3]:
        return 'pie_na'
    if n >= 2 and kinds[0] == 'heng' and 'shu' in kinds[1:]:
        return 'heng_shu'
    return 'top_bottom'


# ---------------------------------------------------------------- loaders
def load_hsk(path):
    levels = []
    current = None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.endswith('级汉字表') or line.endswith('手写字表'):
            current = []
            levels.append(current)
            continue
        m = re.match(r'^\d+\t(.)', line)
        if m and current is not None:
            current.append(m.group(1))
    return levels  # [hsk1..hsk6, hsk7-9, danh sách viết tay…]


def load_mmah(path):
    return {d['character']: d for d in map(json.loads, open(path, encoding='utf-8'))}


def load_cvdict(path):
    cv = {}
    for line in open(path, encoding='utf-8'):
        if line.startswith('#'):
            continue
        m = re.match(r'(\S+) (\S+) \[([^\]]+)\] /(.*)/', line.strip())
        if m and len(m.group(2)) == 1:
            cv.setdefault(m.group(2), []).append(
                {'trad': m.group(1), 'py': m.group(3), 'defs': m.group(4)})
    return cv


def load_hanviet(path):
    txt = open(path, encoding='utf-8').read()
    return json.loads(txt[txt.index('{'):txt.rindex('}') + 1])


def clean_vi(defs: str) -> str:
    parts = []
    for p in defs.split('/'):
        p = re.sub(r'\(LT:[^)]*\)', '', p)        # bỏ lượng từ
        p = re.sub(r'\[[^\]]*\]', '', p)           # bỏ pinyin kèm theo
        p = re.sub(r'\s+', ' ', p).strip(' ;,')
        p = re.sub(r'\s*LT\s*:.*$', '', p).strip(' ;,')   # bỏ "LT: 把"
        if not p or p.startswith('biến thể của') or p.startswith('dạng cổ của'):
            continue
        parts.append(p)
        if len(parts) == 3:
            break
    s = '; '.join(parts)
    return s if len(s) <= 80 else s[:77].rstrip() + '…'


def pick_vi(entries, num_py):
    """Ưu tiên nghĩa có pinyin khớp, bỏ các mục chỉ là họ / tên riêng (pinyin viết hoa)."""
    normal = [e for e in entries if e['py'][:1].islower()]
    for pool in (
        [e for e in normal if e['py'].lower() == num_py],
        normal,
        entries,
    ):
        for e in pool:
            v = clean_vi(e['defs'])
            if v:
                return v
    return ''


def pick_hv(hv, char, entries, num_py):
    trads = [char] + [e['trad'] for e in entries]
    for t in trads:
        d = hv.get(t)
        if not d:
            continue
        if d.get('*'):
            return d['*']
        if d.get(num_py):
            return d[num_py]
        for e in entries:
            if d.get(e['py'].lower()):
                return d[e['py'].lower()]
        for v in d.values():
            if v:
                return v
    return []


def load_tongyong(path):
    out = []
    for line in open(path, encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        ch, num = line.rstrip('\n').split('\t')[:2]
        out.append((ch, int(num)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', default='www/data')
    a = ap.parse_args()

    hsk = load_hsk(os.path.join(a.src, 'hsk30', 'charlist.txt'))
    mmah = load_mmah(os.path.join(a.src, 'dictionary.txt'))
    cv = load_cvdict(os.path.join(a.src, 'CVDICT.u8'))
    hv = load_hanviet(os.path.join(a.src, 'hanvietData.js'))
    tg = load_tongyong(os.path.join(a.src, 'tongyong-guifan-2013.txt'))
    hwd_dir = os.path.join(a.src, 'hanzi-writer-data')
    os.makedirs(a.out, exist_ok=True)
    seen = set()
    by_trad = {}                                   # chữ phồn thể -> các mục từ điển của chữ giản thể tương ứng
    for simp, ents in cv.items():
        for e in ents:
            if len(e['trad']) == 1 and e['trad'] != simp:
                by_trad.setdefault(e['trad'], []).append(e)

    IDS_OPS = set('⿰⿱⿲⿳⿴⿵⿶⿷⿸⿹⿺⿻？')
    HINT_VI = {}                                   # bản dịch tiếng Việt cho gợi ý nguồn gốc (tools/hints_vi.tsv)
    hv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hints_vi.tsv')
    if os.path.exists(hv_path):
        for line in open(hv_path, encoding='utf-8'):
            if '\t' in line:
                k, v = line.rstrip('\n').split('\t', 1)
                HINT_VI[k] = v.strip()
    ET_TYPE = {'pictophonetic': 'pp', 'ideographic': 'id', 'pictographic': 'pg'}

    def short_vi(c):
        ents = cv.get(c) or by_trad.get(c, [])
        info = mmah.get(c, {})
        py = (info.get('pinyin') or [''])[0]
        v = pick_vi(ents, to_numeric(py) if py else '')
        v = v.split(';')[0].strip() if v else (info.get('definition') or '').split(';')[0].split(',')[0].strip()
        if '(' in v and v.split('(')[0].strip():
            v = v.split('(')[0].strip()
        return v[:40]

    def part_info(c):
        r = radical_info(c)
        if r:
            return {'c': c, 'hv': r['hv'], 'vi': r['vi'], 'r': 1}
        info = mmah.get(c, {})
        py = (info.get('pinyin') or [''])[0]
        ents = cv.get(c) or by_trad.get(c, [])
        hvs = pick_hv(hv, c, ents, to_numeric(py) if py else '')
        return {'c': c, 'hv': hvs[0] if hvs else '', 'vi': short_vi(c), 'py': py}

    def analysis(c, info):
        out = {}
        rad = info.get('radical')
        if rad:
            r = radical_info(rad)
            out['rd'] = r if r else {'c': rad, 'hv': (pick_hv(hv, rad, cv.get(rad, []), '') or [''])[0], 'vi': short_vi(rad)}
        ids = info.get('decomposition') or ''
        if ids and ids != '？' and ids != c:
            out['ids'] = ids
        et = info.get('etymology') or {}
        if et.get('type') in ET_TYPE:
            e = {'t': ET_TYPE[et['type']]}
            if c in HINT_VI:
                e['v'] = HINT_VI[c]
            elif et.get('hint') and e['t'] != 'pp':          # 'pp': gợi ý chỉ là nghĩa của bộ, app tự viết câu tiếng Việt
                e['h'] = et['hint'].replace('\xa0', ' ').strip()
            if et.get('semantic'):
                e['s'] = et['semantic']
            if et.get('phonetic'):
                e['p'] = et['phonetic']
            out['et'] = e
        parts = []
        for ch in [et.get('semantic'), et.get('phonetic')] + list(ids):
            if ch and ch not in IDS_OPS and ch != c and ch not in parts and len(parts) < 4:
                parts.append(ch)
        if parts:
            out['pt'] = [part_info(x) for x in parts]
        return out

    def make_item(c, idx):
        c = unicodedata.normalize('NFC', c)
        if c in seen:
            return None
        f = os.path.join(hwd_dir, f'{c}.json')
        if not os.path.exists(f):
            return None
        seen.add(c)
        stroke = json.load(open(f, encoding='utf-8'))
        info = mmah.get(c, {})
        py_list = info.get('pinyin') or []
        py = py_list[0] if py_list else ''
        num_py = to_numeric(py) if py else ''
        entries = cv.get(c) or by_trad.get(c, [])
        return {
            'c': c, 'py': py,
            'hv': ', '.join(pick_hv(hv, c, entries, num_py)[:2]),
            'vi': pick_vi(entries, num_py),
            'en': (info.get('definition') or '')[:80],
            'n': len(stroke['strokes']),
            'rule': detect_rule(info.get('decomposition', ''), stroke['medians']),
            'a': analysis(c, info),
            'd': {'strokes': stroke['strokes'], 'medians': stroke['medians'],
                  'radStrokes': stroke.get('radStrokes', [])},
            '_i': idx,
        }

    def build(chars):
        items = [x for x in (make_item(c, i) for i, c in enumerate(chars)) if x]
        items.sort(key=lambda x: (x['n'], x['_i']))   # dễ -> khó: ít nét trước
        return items

    levels = []

    def write(file, items, title, sub, group):
        for x in items:
            x.pop('_i', None)
        with open(os.path.join(a.out, file), 'w', encoding='utf-8') as fh:
            fh.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in items) + '\n]\n')
        levels.append({'id': len(levels) + 1, 'file': file, 'title': title, 'sub': sub,
                       'group': group, 'count': len(items)})

    names = ['Sơ cấp 1', 'Sơ cấp 2', 'Sơ cấp 3', 'Trung cấp 1', 'Trung cấp 2', 'Trung cấp 3']
    for lv in range(6):                                   # HSK 1–6 (giữ nguyên như cũ)
        write(f'hsk{lv + 1}.json', build(hsk[lv]), f'HSK {lv + 1}', names[lv], 'HSK 1–6')

    adv = build(hsk[6])                                   # HSK 7–9: chia 300 chữ/cấp
    parts = [adv[i:i + CHUNK] for i in range(0, len(adv), CHUNK)]
    for i, part in enumerate(parts):
        write(f'hsk{7 + i}.json', part, f'HSK 7–9 · Phần {i + 1}', f'Cao cấp {i + 1}/{len(parts)}', 'HSK 7–9')

    # Các chữ còn lại trong 通用规范汉字表, theo 3 bậc của bảng: phổ biến trước
    tiers = [('Thông dụng bậc 1', [c for c, n in tg if n <= 3500]),
             ('Thông dụng bậc 2', [c for c, n in tg if 3500 < n <= 6500]),
             ('Thông dụng bậc 3', [c for c, n in tg if n > 6500])]
    k = 0
    for tier_name, chars in tiers:
        items = build(chars)
        chunks = [items[i:i + CHUNK] for i in range(0, len(items), CHUNK)]
        if len(chunks) > 1 and len(chunks[-1]) < 100:      # phần lẻ quá ít: gộp vào phần trước
            chunks[-2].extend(chunks.pop())
        for part in chunks:
            k += 1
            write(f'ext{k}.json', part, f'Mở rộng {k}', tier_name, 'Chữ thông dụng mở rộng')

    # Phần còn lại của bộ dữ liệu nét: chữ phồn thể (chữ Nho) và bộ thủ / chữ hiếm
    import glob
    have = [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(hwd_dir, '*.json'))]
    rest = [c for c in have if len(c) == 1 and c not in seen]
    tg_rank = {c: n for c, n in tg}
    trad_of = {}                                           # chữ phồn thể -> thứ hạng chữ giản thể tương ứng
    for c, ents in cv.items():
        for e in ents:
            if len(e['trad']) == 1 and e['trad'] != c:
                trad_of[e['trad']] = min(trad_of.get(e['trad'], 99999), tg_rank.get(c, 9999))
    trad = sorted([c for c in rest if c in trad_of], key=lambda c: (trad_of[c], c))
    other = sorted([c for c in rest if c not in trad_of])

    def chunked(chars, prefix, title, sub, group, start):
        items = [x for x in (make_item(c, i) for i, c in enumerate(chars)) if x]   # giữ thứ tự phổ biến
        chunks = [items[i:i + CHUNK] for i in range(0, len(items), CHUNK)]
        if len(chunks) > 1 and len(chunks[-1]) < 100:
            chunks[-2].extend(chunks.pop())
        for j, part in enumerate(chunks):
            part.sort(key=lambda x: (x['n'], x['_i']))     # trong mỗi cấp: ít nét trước
            write(f'{prefix}{j + 1}.json', part, f'{title} {j + 1}', sub, group)

    chunked(trad, 'trad', 'Phồn thể', 'Chữ Nho, Hán văn', 'Chữ phồn thể (chữ Nho)', 1)
    chunked(other, 'rare', 'Bộ thủ & chữ hiếm', 'Thành phần chữ, chữ cổ', 'Bộ thủ & chữ hiếm', 1)

    total = sum(l['count'] for l in levels)
    with open(os.path.join(a.out, 'levels.js'), 'w', encoding='utf-8') as fh:
        fh.write('// Tạo tự động bởi tools/build_data.py, không sửa tay\n')
        fh.write('window.VH_LEVELS = ' + json.dumps(levels, ensure_ascii=False) + ';\n')
    for l in levels:
        print(f"{l['id']:>2}. {l['title']:<18} {l['count']:>4} chữ  ({l['sub']})")
    print(f'Tổng: {len(levels)} cấp độ, {total} chữ')


if __name__ == '__main__':
    main()
