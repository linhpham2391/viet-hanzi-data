# Viet Hanzi – Dữ liệu mở / Open data

Dữ liệu chữ Hán dùng trong ứng dụng **Viet Hanzi** (luyện viết chữ Hán cho người Việt), **sau khi đã chỉnh sửa**.
Kho này được công bố miễn phí để mọi người nhận dữ liệu giữ đủ các quyền mà giấy phép gốc trao,
kể cả khi họ dùng ứng dụng qua App Store hoặc Google Play.

> Kho này **chỉ chứa dữ liệu**. Mã nguồn, giao diện, lời khen và nội dung riêng của ứng dụng Viet Hanzi
> không nằm trong kho này và không thuộc các giấy phép dưới đây.

## Tệp

| Tệp | Nội dung |
|---|---|
| `data/hsk1.json` … `hsk10.json` | HSK 3.0 cấp 1–6 và 7–9 (300 chữ/tệp) |
| `data/ext*.json`, `trad*.json`, `rare*.json` | Chữ thông dụng mở rộng, chữ phồn thể, chữ hiếm và bộ thủ |
| `data/levels.js` | Danh sách cấp độ |
| `data/hvwords.json` | Từ tiếng Việt gốc Hán theo từng chữ (thẻ "Bạn biết rồi"): mục CVDICT có âm Hán Việt trùng nghĩa tiếng Việt · CC BY-SA 4.0 |
| `data/vidu_tu_ghep.tsv` | Từ ghép ở nút "Ví dụ" (từ, pinyin, nghĩa tiếng Việt), lấy từ CVDICT, đã chọn lọc, sửa và rút gọn nghĩa · CC BY-SA 4.0. Câu ví dụ là nội dung riêng của Viet Hanzi, không nằm trong kho này |
| `data/names.json` | Chỉ mục chữ cho tính năng "Tên bạn trong chữ Hán" (chứa nghĩa lấy từ CVDICT) |
| `tools/` | Script tạo dữ liệu, gắn tên nét (`addsn.js`), rà và sửa thứ tự nét (`strict.js`, `fix14.js`), bảng dịch gợi ý nguồn gốc chữ sang tiếng Việt |
| `LICENSES/` | Toàn văn mọi giấy phép, `THIRD_PARTY_NOTICES.txt` |

## Nguồn, giấy phép và phần đã chỉnh sửa (theo từng trường)

Mỗi chữ là một đối tượng JSON. **Mỗi trường giữ giấy phép của nguồn gốc của nó:**

| Trường | Nguồn | Bản quyền | Giấy phép | Đã chỉnh sửa |
|---|---|---|---|---|
| `vi`, `a.rd.vi` | [CVDICT](https://github.com/ph0ngp/CVDICT) 1.0.1 | © Phong Phan; dựa trên CC-CEDICT (MDBG) và CEDICT © 1997, 1998 Paul Andrew Denisowski | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Chọn mục theo pinyin, bỏ mục họ/tên riêng, rút gọn, làm sạch, đổi sang JSON |
| `d.strokes`, `d.medians` | [Make Me a Hanzi](https://github.com/skishore/makemeahanzi) graphics.txt qua [hanzi-writer-data](https://github.com/chanind/hanzi-writer-data) 2.0.1 | © 1999 Arphic Technology Co., Ltd.; © 2016 Shaunak Kishore | Arphic Public License | Gộp nhiều chữ vào một tệp; đổi thứ tự một số nét cho đúng quy tắc viết (một số chữ hiếm) |
| `d.sn` | Tên nét chuẩn theo bảng nét GB, lấy qua [cnchar / cnchar-order](https://github.com/theajack/cnchar) rồi đối chiếu với hình nét | © theajack | MIT | Mã hóa mỗi nét một ký tự (xem `tools/addsn.js`); chữ chưa đối chiếu xong thì không có `d.sn` |
| `d.radStrokes`, `unv` | Viet Hanzi | | Cùng giấy phép với trường `d` | `unv: 1` = chữ đang hiệu đính, nét chữ trong dữ liệu có thể khác dạng chuẩn |
| `py`, `en`, `rule`, `a.et` | Make Me a Hanzi dictionary.txt (dựa trên Unihan, CJKlib) | © 2016 Shaunak Kishore | GNU LGPL 3.0 trở lên | Chọn trường; dịch gợi ý nguồn gốc sang tiếng Việt; suy ra quy tắc viết |
| `hvwords.json` | CVDICT + hanviet-pinyin-words | © Phong Phan | CC BY-SA 4.0 | Lọc từ 2–3 chữ có âm Hán Việt xuất hiện nguyên văn trong nghĩa; bỏ tên riêng |
| `vidu_tu_ghep.tsv` | CVDICT | © Phong Phan | CC BY-SA 4.0 | Chọn từ ghép theo chữ HSK; sửa nghĩa sai, rút gọn, ghép pinyin |
| `hv`, `a.rd.hv` | [hanviet-pinyin-words](https://github.com/ph0ngp/hanviet-pinyin-words) | © 2024 Phong Phan | MIT | Chọn âm theo pinyin |
| danh sách chữ HSK | [elkmovie/hsk30](https://github.com/elkmovie/hsk30) | © 2021 Pleco Inc. | MIT | Chia thành nhóm 300 chữ |
| danh sách chữ thông dụng | 通用规范汉字表 qua Unicode Unihan (kTGH) | © Unicode, Inc. | Unicode License v3 | Chia nhóm |

Vì các phần được tổng hợp từ nhiều nguồn, khi dùng lại **một trường nào**, hãy tuân theo **giấy phép của trường đó**
(ví dụ: dùng lại `vi` → ghi công Phong Phan / CVDICT và chia sẻ theo CC BY-SA 4.0).

## Cách ghi công gợi ý

> Nghĩa tiếng Việt: CVDICT © Phong Phan (CC BY-SA 4.0), đã chỉnh sửa bởi Viet Hanzi.
> Nét chữ: Make Me a Hanzi © Arphic Technology, Shaunak Kishore (Arphic Public License).

## Không bảo đảm

Dữ liệu được cung cấp **nguyên trạng**, không kèm bất kỳ bảo đảm nào, theo đúng các điều khoản miễn trừ trong giấy phép gốc.

---

### English summary

Modified Chinese-character data used by the Viet Hanzi app. Each JSON field keeps the license of its source:
`vi` = CVDICT by Phong Phan (CC BY-SA 4.0, modified: selected, shortened, cleaned, converted to JSON);
`d` = Make Me a Hanzi stroke data (Arphic Public License); `py/en/rule/a.et` = Make Me a Hanzi dictionary (LGPL-3.0-or-later);
`hv` = hanviet-pinyin-words (MIT); `d.sn` = stroke names via cnchar (MIT); HSK list = elkmovie/hsk30 (MIT). Full license texts in `LICENSES/`. Provided as is, without warranty.
The Viet Hanzi application code is not part of this repository.
