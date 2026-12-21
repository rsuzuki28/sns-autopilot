from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import sys, os
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
BG = '/home/claude/blog/img5/c7.jpg'
B = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
R = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if not os.path.exists(R): R = '/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc' if os.path.exists('/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc') else B
def f(p, s): return ImageFont.truetype(p, s, index=0)
W, H = 1080, 1350
NAVY = (18, 38, 82); ORANGE = (240, 128, 40); INK = (30, 34, 44)
bg = ImageOps.fit(Image.open(BG).convert('RGB'), (W, H)).filter(ImageFilter.GaussianBlur(14))
bg = Image.blend(bg, Image.new('RGB', (W, H), (12, 24, 52)), 0.35)

def base(page):
    im = bg.copy(); d = ImageDraw.Draw(im)
    d.text((W - 60, H - 50), f'{page}/6', font=f(R, 26), fill=(230, 235, 245), anchor='rm')
    d.text((60, H - 50), '@mr_nor_8', font=f(R, 26), fill=(230, 235, 245), anchor='lm')
    return im, d

def card(d, box, head, rows=None, body=None):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 28, fill=(255, 255, 255))
    d.rounded_rectangle((x0, y0, x1, y0 + 96), 28, fill=NAVY); d.rectangle((x0, y0 + 60, x1, y0 + 96), fill=NAVY)
    d.text(((x0 + x1) // 2, y0 + 48), head, font=f(B, 44), fill='white', anchor='mm')
    y = y0 + 140
    for r in rows or []:
        l, rgt, hl = r
        d.text((x0 + 40, y), l, font=f(R, 38), fill=INK, anchor='lm')
        d.text((x1 - 40, y), rgt, font=f(B, 44 if hl else 38), fill=ORANGE if hl else INK, anchor='rm')
        y += 84
        d.line((x0 + 40, y - 42, x1 - 40, y - 42), fill=(225, 228, 235), width=2)
    if body:
        for line in body:
            d.text((x0 + 40, y), line, font=f(R, 38), fill=INK, anchor='lm'); y += 64

# 1 hook
im, d = base(1)
d.text((W // 2, 300), 'ANAダイヤ修行', font=f(B, 80), fill='white', anchor='mm')
d.text((W // 2, 420), '5日間の費用', font=f(B, 96), fill='white', anchor='mm')
d.text((W // 2, 540), '全部公開', font=f(B, 96), fill='white', anchor='mm')
d.rounded_rectangle((140, 660, 940, 860), 36, fill=(255, 255, 255))
d.text((W // 2, 760), '1,183,855円', font=f(B, 104), fill=ORANGE, anchor='mm')
d.text((W // 2, 960), '19区間すべてプレミアムクラス', font=f(B, 50), fill='white', anchor='mm')
d.text((W // 2, 1040), '50,228PP（予約内容ベース）', font=f(R, 40), fill='white', anchor='mm')
d.text((W // 2, 1150), '保存して見返してね →', font=f(R, 38), fill=(255, 220, 180), anchor='mm')
im.save(f'{OUT}/slide-01.jpg', quality=90)
# 2 days 1-3
im, d = base(2)
card(d, (70, 120, 1010, 1230), '1〜3日目（羽田⇔石垣・那覇）', [
    ('1日目　12,196PP', '281,430円', False), ('2日目　12,787PP', '310,745円', False), ('3日目　12,441PP', '286,820円', False),
    ('3日で 37,424PP', '878,995円', True)], ['同じ4区間を3回。', '予約も乗り継ぎも毎回同じで、', '考えることがない＝仕事に集中できる。'])
im.save(f'{OUT}/slide-02.jpg', quality=90)
# 3 days 4-5
im, d = base(3)
card(d, (70, 120, 1010, 1230), '4・5日目（残りPPに合わせる）', [
    ('4日目　7,819PP', '202,190円', False), ('5日目　4,985PP', '102,670円', False), ('合計　50,228PP', '1,183,855円', True)],
    ['4日目：石垣→那覇→伊丹→羽田', '5日目：羽田→伊丹→新千歳→羽田', '5万PPを「少しだけ超える」ように', '最後の2日でPPを調整。'])
im.save(f'{OUT}/slide-03.jpg', quality=90)
# 4 unit price
im, d = base(4)
card(d, (70, 120, 1010, 1230), '1PPあたりいくら？', [
    ('平均', '23.6円/PP', True), ('いちばん安い日（5日目）', '20.6円', False), ('いちばん高い日（4日目）', '25.9円', False)],
    ['短い区間はPPが伸びない。', 'でも端数合わせには便利。', '', 'PP単価より「日数」と', '「1日を仕事に使えるか」で組む。'])
im.save(f'{OUT}/slide-04.jpg', quality=90)
# 5 tips
im, d = base(5)
card(d, (70, 120, 1010, 1230), '安く積む3つのコツ', [
    ('① 1区間だけANAカード優待', '約17.3円/PP', True), ('② 長い区間に株主優待', '約17.4円/PP', True), ('③ 同日折り返しは往復運賃', '約5%安い', True)],
    ['', '※搭乗時点の運賃・積算率。', '　最新はANA公式で確認を。'])
im.save(f'{OUT}/slide-05.jpg', quality=90)
# 6 CTA
im, d = base(6)
d.text((W // 2, 360), '1日ずつの実額は', font=f(B, 70), fill='white', anchor='mm')
d.text((W // 2, 460), 'ブログに全部書きました', font=f(B, 70), fill='white', anchor='mm')
d.rounded_rectangle((140, 600, 940, 760), 36, fill=(255, 255, 255))
d.text((W // 2, 680), 'プロフィールのリンクから', font=f(B, 54), fill=NAVY, anchor='mm')
d.text((W // 2, 900), '保存して次の修行計画に', font=f(B, 54), fill='white', anchor='mm')
d.text((W // 2, 990), '経営者の快適な修行を発信中', font=f(R, 42), fill='white', anchor='mm')
d.text((W // 2, 1070), 'フォローで続きをチェック', font=f(R, 42), fill=(255, 220, 180), anchor='mm')
im.save(f'{OUT}/slide-06.jpg', quality=90)
print('done')
