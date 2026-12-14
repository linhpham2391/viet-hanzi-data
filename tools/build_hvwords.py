#!/usr/bin/env python3
"""Tạo www/data/hvwords.json: với mỗi chữ, vài từ tiếng Việt gốc Hán người Việt đã biết sẵn.

Cách lọc (để không sinh từ "tiếng Việt giả"):
  một từ Trung (2–3 chữ) trong CVDICT chỉ được nhận khi âm Hán Việt ghép lại của nó
  xuất hiện NGUYÊN VĂN trong chính phần nghĩa tiếng Việt của CVDICT.
  Ví dụ 學生 → "học sinh", nghĩa CVDICT: "học sinh; trẻ đi học" → nhận.
Nguồn: CVDICT (CC BY-SA 4.0, Phong Phan) + hanviet-pinyin-words (MIT). Kết quả theo CC BY-SA 4.0.
"""
import json, os, re, unicodedata, itertools

SRC = '/home/claude/dl/srcdata'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'www', 'data')

hv = json.loads(open(f'{SRC}/hanvietData.js', encoding='utf-8').read().split('=', 1)[1].strip().rstrip(';'))

# chữ có trong app + cấp độ (để ưu tiên từ dễ)
levels = re.search(r'window\.VH_LEVELS\s*=\s*(\[.*\])', open(f'{DATA}/levels.js', encoding='utf-8').read(), re.S).group(1)
levels = json.loads(levels)
rank, app_chars = {}, set()
for i, L in enumerate(levels):
    for e in json.load(open(f"{DATA}/{L['file']}", encoding='utf-8')):
        app_chars.add(e['c'])
        rank.setdefault(e['c'], i + 1)

def readings(ch, py):
    d = hv.get(ch)
    if not d: return []
    base = re.sub(r'\d', '', py.lower())
    exact = d.get(py.lower()) or []
    if exact: return exact
    same = [r for k, v in d.items() if re.sub(r'\d', '', k) == base for r in v]
    if same: return same
    return [r for v in d.values() for r in v]

CJK = re.compile(r'^[㐀-鿿\U00020000-\U0002ffff]{2,3}$')
BAD = re.compile(r'\b(họ |tên người|tên riêng|địa danh|tỉnh |huyện|thành phố|quận |sông |núi |triều đại|niên hiệu|tên một|viết tắt|biến thể)', re.I)
norm = lambda s: unicodedata.normalize('NFC', s.lower())
# Chuẩn hóa vị trí dấu thanh (hoả = hỏa, thuỷ = thủy): tách dấu thanh ra cuối mỗi âm tiết
TONES = {'\u0300': '2', '\u0301': '1', '\u0309': '3', '\u0303': '4', '\u0323': '5'}
def canon_word(w):
    d = unicodedata.normalize('NFD', w.lower()); t = ''
    base = ''.join(ch for ch in d if not (ch in TONES and not (t := t or TONES[ch])) and ch not in TONES)
    return unicodedata.normalize('NFC', base) + t
WORD = re.compile(r'[^\W\d_]+')
def canon_text(s): return ' '.join(canon_word(w) for w in WORD.findall(s))
KEEP_PROPER = {'trung quốc','quốc hội','việt nam','nhật bản','hàn quốc','hà nội','thái lan','ấn độ','trung đông','đông nam á','thượng hải','bắc kinh','quảng đông','châu á','châu âu','châu phi','mỹ quốc','anh quốc','pháp quốc','đài loan','hương cảng','trung hoa','phật giáo','nho giáo','đạo giáo','thiên chúa','tết trung thu','trung thu','xuân tiết'}

cands = {}   # char -> list of (score, word, hvphrase, gloss)
line_re = re.compile(r'^(\S+) (\S+) \[([^\]]+)\] /(.+)/\s*$')
for line in open(f'{SRC}/CVDICT.u8', encoding='utf-8'):
    if line.startswith('#'): continue
    m = line_re.match(line)
    if not m: continue
    trad, simp, pys, defs = m.groups()
    if not CJK.match(simp): continue
    pys = pys.split()
    if len(pys) != len(simp): continue
    if BAD.search(defs): continue
    glosses = [g for g in defs.split('/') if g and not g.startswith('LT:') and not g.startswith('CL:')]
    if not glosses: continue
    dn = ' | '.join(canon_text(g) for g in glosses)
    opts = [readings(c, p) or readings(t, p) for c, t, p in zip(simp, trad, pys)]
    if not all(opts): continue
    hit = None
    for combo in itertools.islice(itertools.product(*opts), 16):
        phrase = canon_text(' '.join(combo))
        if re.search(r'(?<![\w])' + re.escape(phrase) + r'(?![\w])', dn):
            hit = norm(' '.join(combo)); hitc = phrase; break
    if not hit: continue
    # nghĩa ngắn: mục nghĩa chứa đúng cụm Hán Việt, cắt gọn
    g = next((x for x in glosses if hitc in canon_text(x)), glosses[0])
    g = re.sub(r'\s*\([^)]*\)', '', g).strip(' ;,')
    g = next((part.strip() for part in g.split(';') if hitc in canon_text(part)), g.split(';')[0].strip())
    # tên riêng (viết hoa) chỉ giữ vài tên rất quen
    if g[:1].isupper() and hit not in KEEP_PROPER: continue
    if g[:1].isupper(): hit = g if canon_text(g) == hitc else hit
    # dùng đúng cách viết trong nghĩa (hỏa/hoả theo kiểu phổ biến)
    mm = re.search(r'(?i)(?<![\w])(' + r'\s+'.join(r'[^\W\d_]+' for _ in hitc.split()) + r')(?![\w])', g)
    if mm and canon_text(mm.group(1)) == hitc: hit = mm.group(1) if g[:1].isupper() else mm.group(1).lower()
    if len(g) > 40: g = g[:38].rsplit(' ', 1)[0] + '…'
    for word in {simp, trad}:
        lv = [rank.get(c, 40) for c in word]
        score = sum(lv) + (len(word) - 2) * 6 + (0 if canon_text(g) == hitc else 3)
        for c in set(word):
            if c in app_chars:
                cands.setdefault(c, []).append((score, word, hit, g))

out = {}
for c, L in cands.items():
    L.sort(key=lambda x: (x[0], x[1]))
    seen, picked = set(), []
    for s, w, h, g in L:
        if w in seen or h in seen: continue
        seen.add(w); seen.add(h)
        picked.append([w, h, g])
        if len(picked) == 4: break
    out[c] = picked

json.dump(out, open(f'{DATA}/hvwords.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
cov = sum(1 for c in app_chars if c in out)
print(f'{len(out)} chữ có từ Hán Việt / {len(app_chars)} chữ trong app ({cov*100//len(app_chars)}%)')
for c in '学國国家人大中好爱水火':
    print(c, out.get(c))
