#!/usr/bin/env python3
"""產生主站「免費下載」PDF（A4，黑白可印）。

用法：python3 scripts/downloads/make_downloads.py [id ...]
輸出：public/downloads/<file>.pdf 與 public/images/downloads/<id>.jpg（第一頁預覽）
做法：每份先組成 HTML，再用本機 Chrome headless 轉 PDF（中文字型用系統 PingFang）。
地圖輪廓取自 src/data/world-map.ts（Natural Earth，公有領域）。
"""
import datetime, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'public' / 'downloads'
PREV = ROOT / 'public' / 'images' / 'downloads'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
WD = '一二三四五六日'

CSS = """
@page{size:A4;margin:12mm 13mm 11mm}
*{box-sizing:border-box}
body{font-family:"PingFang TC","Noto Sans TC",sans-serif;color:#111;font-size:11.5pt;line-height:1.55;margin:0}
.page{page-break-after:always;position:relative;height:272mm;overflow:hidden}
.page:last-child{page-break-after:auto}
h1{font-size:20pt;margin:0 0 2mm;letter-spacing:.5px}
h2{font-size:13pt;margin:5mm 0 2mm}
.name{font-size:11pt;margin:0 0 3mm}
.hint{font-size:10.5pt;color:#333;margin:0 0 3mm}
table{border-collapse:collapse;width:100%}
th,td{border:1px solid #333;padding:1.6mm 2mm;text-align:left;vertical-align:middle;font-size:10.5pt}
th{background:#eee;font-weight:700;text-align:center}
td.c{text-align:center}
.box{display:inline-block;width:4.2mm;height:4.2mm;border:1.3px solid #111;vertical-align:-0.8mm;margin-right:1.2mm}
.foot{position:absolute;left:0;right:0;bottom:0;border-top:1px solid #999;padding-top:1.5mm;font-size:7.5pt;color:#444;display:flex;justify-content:space-between;white-space:nowrap}
.line{display:inline-block;border-bottom:1px solid #111;min-width:28mm;height:6mm;vertical-align:bottom}
.cols{display:flex;gap:8mm}.cols>div{flex:1}
ol.q{margin:0;padding-left:6mm}ol.q li{margin:0 0 3.2mm}
.tip{border:1px solid #333;border-radius:2mm;padding:2.5mm 3.5mm;font-size:10pt;margin-top:4mm}
.gray{background:#f3f3f3}
"""


def foot(more):
    return (f'<div class="foot"><span>薇佳媽媽 chparenting.com/downloads/　歡迎老師與家長列印使用</span>'
            f'<span>{more}</span></div>')


def page(body, more=''):
    return f'<section class="page">{body}{foot(more)}</section>'


NAME = '<p class="name">班級：<span class="line"></span>　姓名：<span class="line"></span>　日期：<span class="line"></span></p>'


# ---------- 1. 七大洲五大洋 ----------
def world_map_svg(show_names=False):
    src = (ROOT / 'src' / 'data' / 'world-map.ts').read_text(encoding='utf-8')
    outline = re.search(r"MAP_OUTLINE = '([^']+)'", src).group(1)
    block = re.search(r'CONTINENT_PATHS[^{]*\{(.*?)\n\};', src, re.S).group(1)
    paths = dict(re.findall(r"'([a-z-]+)': '([^']+)'", block))
    lab = re.search(r'LABEL_XY[^{]*\{(.*?)\n\};', src, re.S).group(1)
    xy = {k: (float(x), float(y)) for k, x, y in re.findall(r"'([a-z-]+)': \[([\d.]+), ([\d.]+)\]", lab)}
    assert len(paths) == 7 and len(xy) == 13, (len(paths), len(xy))
    num = {'europe': '1', 'africa': '2', 'asia': '3', 'oceania': '4', 'antarctica': '5', 'north-america': '6',
           'south-america': '7', 'arctic': 'A', 'atlantic-l': 'B', 'atlantic-r': 'B', 'indian': 'C', 'pacific': 'D',
           'southern': 'E'}
    s = [f'<svg viewBox="0 0 1000 507.2" style="width:100%;display:block" xmlns="http://www.w3.org/2000/svg">',
         f'<path d="{outline}" fill="#fff" stroke="#222" stroke-width="1.5"/>']
    for d in paths.values():
        s.append(f'<path d="{d}" fill="#fff" stroke="#222" stroke-width="1.1" stroke-linejoin="round"/>')
    s.append('<g font-weight="700" font-size="24" fill="#111" text-anchor="middle">')
    for k, (x, y) in xy.items():
        if k in paths:
            s.append(f'<circle cx="{x}" cy="{y - 8}" r="16" fill="#fff" stroke="#222" stroke-width="1.5"/>')
        else:
            s.append(f'<rect x="{x - 16}" y="{y - 24}" width="32" height="32" rx="6" fill="#fff" stroke="#222" stroke-width="1.5"/>')
        s.append(f'<text x="{x}" y="{y}">{num[k]}</text>')
    s.append('</g></svg>')
    return '\n'.join(s)


CONT = [('1', '歐洲'), ('2', '非洲'), ('3', '亞洲'), ('4', '大洋洲'), ('5', '南極洲'), ('6', '北美洲'), ('7', '南美洲')]
OCEAN = [('A', '北極海'), ('B', '大西洋'), ('C', '印度洋'), ('D', '太平洋'), ('E', '南極海')]
FACTS = [('最大的洲是哪一個？', '亞洲'), ('最小的洲是哪一個？', '大洋洲'), ('最大的洋是哪一個？', '太平洋'),
         ('最小的洋是哪一個？', '北極海'), ('第二大的洲是哪一個？', '非洲'), ('哪一個洋一整圈環繞著南極洲？', '南極海'),
         ('台灣在哪一個洲？', '亞洲'), ('哪一個洲沒有國家，也沒有長住的居民？', '南極洲'),
         ('亞馬遜雨林在哪一個洲？', '南美洲'), ('哪一個洋在美洲與歐洲、非洲之間？', '大西洋'),
         ('格陵蘭算在哪一個洲？', '北美洲'), ('哪一個洲和亞洲連在同一塊陸地上？', '歐洲')]


def continents():
    more = '互動地圖：chparenting.com/tools/continents-oceans/　輪廓：Natural Earth（公有領域）'

    def blanks(ans):
        def col(title, rows):
            li = ''.join(f'<div style="margin:0 0 2.6mm">{n}．' + (f'<b>{a}</b>' if ans else '<span class="line" style="min-width:42mm"></span>') + '</div>' for n, a in rows)
            return f'<div><h2 style="margin-top:3mm">{title}</h2>{li}</div>'
        return f'<div class="cols">{col("七大洲（圓圈 1～7）", CONT)}{col("五大洋（方框 A～E）", OCEAN)}</div>'

    p1 = page(f'<h1>七大洲五大洋　空白地圖</h1>{NAME}<p class="hint">把地圖上號碼對應的洲（1～7）和洋（A～E）名稱寫在下面。B 出現兩次，是同一個洋。</p>'
              f'{world_map_svg()}{blanks(False)}', more)
    q = ''.join(f'<li>{t}<br><span class="line" style="min-width:60mm"></span></li>' for t, _ in FACTS)
    p2 = page(f'<h1>七大洲五大洋　學習單</h1>{NAME}'
              '<h2>一、排排看：從最大排到最小</h2>'
              '<p class="hint">七大洲：' + ' ＞ '.join(['<span class="line" style="min-width:17mm"></span>'] * 7) + '</p>'
              '<p class="hint">五大洋：' + '　＞　'.join(['<span class="line" style="min-width:24mm"></span>'] * 5) + '</p>'
              f'<h2>二、想一想，寫出答案</h2><div style="column-count:2;column-gap:10mm"><ol class="q">{q}</ol></div>'
              '<div class="tip"><b>口訣</b>　七大洲：亞非北南美，南極歐大洋。　五大洋：太大印南北。</div>', more)
    a = ''.join(f'<li>{t}　<b>{x}</b></li>' for t, x in FACTS)
    p3 = page('<h1>七大洲五大洋　解答</h1><p class="hint">給老師與家長對答案用。</p>'
              f'<h2>空白地圖</h2>{blanks(True)}'
              '<h2>一、排排看</h2><p>七大洲：亞洲 ＞ 非洲 ＞ 北美洲 ＞ 南美洲 ＞ 南極洲 ＞ 歐洲 ＞ 大洋洲</p>'
              '<p>五大洋：太平洋 ＞ 大西洋 ＞ 印度洋 ＞ 南極海 ＞ 北極海</p>'
              f'<h2>二、想一想</h2><div style="column-count:2;column-gap:10mm"><ol class="q" style="font-size:10.5pt">{a}</ol></div>'
              '<div class="tip">面積排名依各洲陸地面積與五大洋分列的海洋面積；不同教科書的數字略有出入，但排名一致。「南極海」有些課本寫作「南冰洋」，以孩子的課本用字為準。</div>', more)
    return p1 + p2 + p3


# ---------- 2. 寒假 21 天 ----------
def day(d):
    return f'{d.month}/{d.day}（{WD[d.weekday()]}）'


def winter():
    more = '免費線上練習：learn.chparenting.com'
    start = datetime.date(2027, 1, 21)
    assert start.weekday() == 3 and datetime.date(2027, 2, 11).weekday() == 3
    rows = ''
    for i in range(21):
        d = start + datetime.timedelta(days=i)
        cny = d >= datetime.date(2027, 2, 4)
        if cny:
            task = '<span class="box"></span>10 題（10 分鐘）'
            cls = ' class="gray"'
        else:
            task = '<span class="box"></span>數學 15　<span class="box"></span>國語 10　<span class="box"></span>英文 15'
            cls = ''
        wk = '第一週' if i < 7 else ('第二週' if i < 14 else '春節')
        head = f'<td class="c" rowspan="7"><b>{wk}</b></td>' if i % 7 == 0 else ''
        rows += f'<tr{cls}>{head}<td class="c">{i + 1}</td><td>{day(d)}</td><td>{task}</td><td></td></tr>'
    p1 = page('<h1>2027 寒假 21 天學習計畫表</h1>'
              '<p class="name">姓名：<span class="line"></span>　年級：<span class="line" style="min-width:16mm"></span>　我這個寒假要補強的單元：<span class="line" style="min-width:50mm"></span></p>'
              '<p class="hint">1/21（四）～2/10（三），2/11（四）開學。每天 40 分鐘，做完一項打勾；春節 7 天改成每天 10 題。各校日期以學校公告為準。</p>'
              '<table style="font-size:10pt"><tr><th style="width:15mm">週</th><th style="width:10mm">天</th><th style="width:26mm">日期</th><th>今天做完打勾</th><th style="width:52mm">今天做了什麼／錯最多的題</th></tr>'
              f'{rows}</table>'
              '<div class="tip">第一週：寒假作業先寫一半，數學做一次上學期總複習找弱項。　第二週：寒假作業寫完，數學只補弱的單元。　2/10 晚上：收書包、放進寒假作業、按上學時間睡覺。</div>', more)
    hours = ''.join(f'<tr><td class="c" style="height:9.6mm">{h}:00</td><td></td><td></td></tr>' for h in range(7, 22))
    p2 = page('<h1>寒假每日作息表</h1>'
              '<p class="name">姓名：<span class="line"></span>　貼在冰箱或書桌前，和孩子一起填。</p>'
              '<p class="hint">先填三件固定的事：起床、40 分鐘學習時段、睡覺。其他時間留給玩和家人。</p>'
              '<table><tr><th style="width:22mm">時間</th><th>平常日（第一、二週）</th><th>春節（2/4～2/10）</th></tr>'
              f'{hours}</table>'
              '<div class="cols" style="margin-top:4mm"><div class="tip" style="margin-top:0"><b>40 分鐘怎麼分</b><br>數學 15 分鐘：只做弱的那個單元<br>國語 10 分鐘：生字或讀一段課文<br>英文 15 分鐘：一天一個單元的單字</div>'
              '<div class="tip" style="margin-top:0"><b>我們家的約定</b><br>起床時間：<span class="line" style="min-width:22mm"></span><br>學習時段：<span class="line" style="min-width:22mm"></span><br>睡覺時間：<span class="line" style="min-width:22mm"></span></div></div>', more)
    return p1 + p2


# ---------- 3. 開學收心 ----------
BACK = [('2/4（四）', '作息', '起床比前一天早 30 分鐘；晚上 10 點前上床'),
        ('2/5（五）除夕', '作息', '可以守夜，隔天起床不往後推超過一小時'),
        ('2/6（六）初一', '作息', '早餐前做 10 題（基本運算或九九乘法）'),
        ('2/7（日）初二', '作息', '晚上回家時間固定；車上玩英文單字接龍'),
        ('2/8（一）初三', '學習狀態', '20 分鐘：檢查寒假作業有沒有漏，缺的補完'),
        ('2/9（二）初四', '學習狀態', '20 分鐘：翻下學期課本第一課，數學 5 題、英文單字 10 個'),
        ('2/10（三）初五', '收尾', '收書包、削鉛筆；按上學時間起床和上床，當作開學預演')]


def back_to_school():
    more = '免費線上練習：learn.chparenting.com/math'
    rows = ''.join(f'<tr><td class="c" style="height:15mm"><span class="box" style="width:6mm;height:6mm;margin:0"></span></td><td>{d}</td><td class="c">{k}</td><td>{t}</td><td></td></tr>' for d, k, t in BACK)
    bag = ['寒假作業（全部寫完、簽名）', '下學期課本與習作', '鉛筆盒：削好的鉛筆、橡皮擦、尺', '聯絡簿', '水壺、餐具、手帕或衛生紙', '室內鞋／運動服（看學校規定）', '學校要交回的通知單或回條', '鬧鐘調回上學時間']
    bl = ''.join(f'<div style="margin:0 0 2.6mm"><span class="box"></span>{b}</div>' for b in bag)
    return page('<h1>開學收心 7 天倒數表（2027 寒假版）</h1>'
                '<p class="name">姓名：<span class="line"></span>　2/11（四）開學</p>'
                '<p class="hint">每天只做一件事，做完打勾。前 4 天只管作息，後 3 天每天 20 分鐘。各校開學日以學校公告為準。</p>'
                '<table><tr><th style="width:13mm">完成</th><th style="width:37mm">日期</th><th style="width:20mm">重點</th><th>今天這一件事</th><th style="width:34mm">起床／睡覺時間</th></tr>'
                f'{rows}</table>'
                f'<h2>2/10 晚上：書包檢查表</h2><div style="column-count:2;column-gap:10mm">{bl}</div>'
                '<div class="tip"><b>兩條線守住就好</b>　① 起床時間每天往前 15 到 30 分鐘。　② 每天 10 題，早上出門前做完，做完就不再提功課。</div>', more)


# ---------- 4. 英檢初級 1/9 聽讀 ----------
SPRINT = [('12/30（三）', '收考試通知 email，確認考區、到場時間、證件', '聽力 10・閱讀 15・錯題 5'),
          ('12/31（四）', '半份模擬測驗的聽力（15 題）', '聽力 15・錯題 15'),
          ('1/1（五）', '半份模擬測驗的閱讀（15 題）', '閱讀 20・錯題 10'),
          ('1/2（六）', '完整模擬一次（聽力 30 題＋閱讀 30 題，約 55 分鐘）', '當天只做這件事'),
          ('1/3（日）', '檢討模擬：聽力、閱讀分開看，找出弱的那一科', '錯題 30'),
          ('1/4（一）', '弱科單元 1 個', '弱科 20・另一科 10'),
          ('1/5（二）', '弱科單元 1 個', '弱科 20・另一科 10'),
          ('1/6（三）', '聽力：看圖辨義、問答各 10 題，練「聽一次就選」', '聽力 20・錯題 10'),
          ('1/7（四）', '閱讀：段落填空、閱讀理解各 1 篇，先看題目再看文章', '閱讀 20・錯題 10'),
          ('1/8（五）', '只看錯題本，早睡', '錯題 15，結束')]


def gept(part='all'):
    more = '各單元練習單與模擬測驗：learn.chparenting.com/elementary'
    rows = ''.join(f'<tr><td class="c" style="height:11mm"><span class="box" style="width:5.5mm;height:5.5mm;margin:0"></span></td><td>{d}</td><td>{t}</td><td>{m}</td></tr>' for d, t, m in SPRINT)
    bring = ['身分證件正本（國中生（含）以下可用健保卡正本）', '考試通知（12/30 起以 email 寄發，沒收到就登入全民英檢網查詢）', '文具：依考試通知上的說明準備，前一天放進透明袋', '手機關機、取消鬧鈴；手機與智慧手錶不能帶到座位']
    bl = ''.join(f'<div style="margin:0 0 2.2mm"><span class="box"></span>{b}</div>' for b in bring)
    p1 = page('<h1>全民英檢初級　1/9 聽讀　考前 10 天衝刺表</h1>'
              '<p class="name">姓名：<span class="line"></span>　考區／到場時間：<span class="line" style="min-width:60mm"></span></p>'
              '<p class="hint">2027 年 1 月 9 日（六）聽讀測驗。每天 30 分鐘，做完打勾。</p>'
              '<table><tr><th style="width:13mm">完成</th><th style="width:27mm">日期</th><th>做什麼</th><th style="width:50mm">30 分鐘怎麼分</th></tr>'
              f'{rows}</table>'
              '<h2>模擬測驗成績紀錄（1/2）</h2>'
              '<table><tr><th>聽力（滿分 120）</th><th>閱讀（滿分 120）</th><th>兩科總和</th><th>弱的那一科</th></tr>'
              '<tr><td style="height:11mm"></td><td></td><td></td><td></td></tr></table>'
              '<p class="hint" style="margin-top:1.5mm">通過標準：兩科總和達 160 分，且其中任一科不低於 72 分。</p>'
              f'<h2>考試當天帶什麼</h2>{bl}', more)
    lines = ''.join(f'<tr><td class="c" style="height:10.4mm">{i}</td><td></td><td></td><td class="c"><span class="box" style="margin:0"></span></td></tr>' for i in range(1, 21))
    p2 = page('<h1>英文單字聽寫單（20 格）</h1>'
              '<p class="name">班級：<span class="line"></span>　姓名：<span class="line"></span>　單元：<span class="line"></span>　答對：<span class="line" style="min-width:14mm"></span>／20</p>'
              '<p class="hint">老師或家長念單字（每個念兩次），孩子寫英文，再寫中文意思。對完答案，錯的打勾，隔天只重考打勾的。</p>'
              '<table><tr><th style="width:12mm">題號</th><th>英文</th><th>中文意思</th><th style="width:18mm">要重考</th></tr>'
              f'{lines}</table>'
              '<div class="tip">單字從哪裡來：learn.chparenting.com/elementary 的初級 20 個單元，每個單元都有單字發音與可列印的練習單，一週考一個單元剛好。</div>', more)
    return (p1 + p2) if part == 'all' else p2


# ---------- 5. 五線譜 ----------
STEP = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
SOL = ['Do', 'Re', 'Mi', 'Fa', 'Sol', 'La', 'Si']


def staff(w=640, notes=None, clef=True, answers=False, label=False):
    """一行五線譜。notes：以中央 C 為 0 的音級（D=1、E=2 在第一線…F5=10 在第五線）。"""
    top, gap = 30, 14
    ys = [top + i * gap for i in range(5)]
    e4 = ys[4]
    h = 128 if (notes and label) else 100
    s = [f'<svg viewBox="0 0 {w} {h}" style="width:100%;display:block" xmlns="http://www.w3.org/2000/svg">']
    for y in ys:
        s.append(f'<line x1="0" x2="{w}" y1="{y}" y2="{y}" stroke="#111" stroke-width="1.2"/>')
    s.append(f'<line x1="0.6" x2="0.6" y1="{ys[0]}" y2="{ys[4]}" stroke="#111" stroke-width="1.2"/>'
             f'<line x1="{w - 0.6}" x2="{w - 0.6}" y1="{ys[0]}" y2="{ys[4]}" stroke="#111" stroke-width="1.2"/>')
    if clef:
        s.append(f'<text x="6" y="{ys[4] + 22}" font-size="118" font-family="Apple Symbols, serif">𝄞</text>')
    if notes:
        x0, dx = 100, (w - 120) / len(notes)
        for i, n in enumerate(notes):
            x = x0 + i * dx
            y = e4 - (n - 2) * gap / 2
            if n == 0:
                s.append(f'<line x1="{x - 17}" x2="{x + 17}" y1="{y}" y2="{y}" stroke="#111" stroke-width="1.2"/>')
            s.append(f'<ellipse cx="{x}" cy="{y}" rx="9.5" ry="6.6" fill="#fff" stroke="#111" stroke-width="2.4" transform="rotate(-18 {x} {y})"/>')
            if label:
                name = f'{SOL[n % 7]}／{STEP[n % 7]}' if answers else ''
                s.append(f'<text x="{x}" y="121" font-size="15" font-weight="700" text-anchor="middle" fill="#111">{name}</text>')
                if not answers:
                    s.append(f'<line x1="{x - 26}" x2="{x + 26}" y1="122" y2="122" stroke="#111" stroke-width="1"/>')
    s.append('</svg>')
    return ''.join(s)


ROWS = [[2, 4, 6, 8, 10, 3, 5, 7], [9, 0, 1, 4, 7, 2, 5, 8], [6, 3, 0, 9, 1, 10, 4, 7], [5, 2, 8, 0, 6, 3, 9, 1]]
ROW_TITLE = ['第 1 行：前五個在線上，後三個在間裡', '第 2 行：有中央 Do，注意下面那條短短的加線', '第 3 行：混合練習', '第 4 行：混合練習']


def music():
    more = '免費線上樂理練習：learn.chparenting.com/music'
    blank = ''.join(f'<div style="margin-bottom:1.5mm">{staff(clef=False)}</div>' for _ in range(8))
    p1 = page('<h1 style="font-size:15pt">空白五線譜</h1><p class="name" style="margin-bottom:5mm">姓名：<span class="line"></span>　曲名：<span class="line" style="min-width:60mm"></span></p>' + blank, more)

    def prac(ans):
        return ''.join(f'<p class="hint" style="margin:3mm 0 0"><b>{t}</b></p>{staff(notes=r, label=True, answers=ans)}' for t, r in zip(ROW_TITLE, ROWS))
    guide = ('<div class="tip" style="margin-top:2mm"><b>高音譜號的五條線與四個間（從下往上數）</b><br>'
             '線：Mi（E）、Sol（G）、Si（B）、Re（D）、Fa（F）　　間：Fa（F）、La（A）、Do（C）、Mi（E）<br>'
             '中央 Do（C）在五線譜下面加一條短線上；Re（D）貼在第一線的下面。</div>')
    p2 = page(f'<h1>五線譜認音練習單</h1>{NAME}<p class="hint">在每個音符下面的橫線寫出唱名和音名，例如：Do／C。</p>{prac(False)}{guide}', more)
    p3 = page(f'<h1>五線譜認音練習單　解答</h1><p class="hint">唱名／音名。給老師與家長對答案用。</p>{prac(True)}{guide}', more)
    return p1 + p2 + p3


# ---------- 7. 寒假作業一週倒推表 ----------
def homework_countdown():
    more = '線上補應用題：learn.chparenting.com/math'
    lst = ''.join('<tr><td style="height:7.6mm"></td><td></td><td class="c">簡單　中　難</td><td class="c"><span class="box"></span>要　<span class="box"></span>不用</td></tr>' for _ in range(5))
    days = ''
    for i in range(1, 8):
        if i == 7:
            days += ('<tr class="gray"><td class="c" style="height:9.5mm"><b>7</b></td><td></td>'
                     '<td colspan="3"><b>只檢查，不排新作業：</b><span class="box"></span>每項都完成　<span class="box"></span>名字座號寫了　<span class="box"></span>該簽名的簽了</td>'
                     '<td class="c"><span class="box" style="margin:0"></span></td></tr>')
        else:
            days += f'<tr><td class="c" style="height:9.5mm"><b>{i}</b></td><td></td><td></td><td></td><td></td><td class="c"><span class="box" style="margin:0"></span></td></tr>'
    bag = ['每一本作業都寫上名字、班級、座號', '需要家長簽名的地方都簽了', '作業按科目放好，放進書包', '聯絡簿、鉛筆盒、水壺都準備好', '隔天要穿的衣服放在固定位置', '鬧鐘設好，前一晚早點睡']
    bl = ''.join(f'<div style="margin:0 0 2.2mm"><span class="box"></span>{b}</div>' for b in bag)
    return page('<h1>寒假作業一週倒推表</h1>'
                '<p class="name">姓名：<span class="line"></span>　開學日：<span class="line" style="min-width:22mm"></span>　離開學還有 <span class="line" style="min-width:12mm"></span> 天</p>'
                '<p class="hint">先不要寫，把作業全部攤在桌上列清單，再把份量分到每一天。最後一天留給檢查。請孩子自己填。</p>'
                '<h2 style="margin-top:2mm">第一步：還剩哪些作業</h2>'
                '<table><tr><th>作業</th><th style="width:34mm">剩多少頁／篇</th><th style="width:38mm">難度（自己圈）</th><th style="width:40mm">需要大人幫忙嗎</th></tr>'
                f'{lst}</table>'
                '<h2>第二步：倒推每天的份量</h2>'
                '<p class="hint" style="margin-bottom:2mm">算法：剩下的頁數 ÷ 可以用的天數（總天數減 1）。例：數學 12 頁 ÷ 6 天 ＝ 每天 2 頁。</p>'
                '<table><tr><th style="width:11mm">天</th><th style="width:26mm">日期</th><th>數學</th><th>國語</th><th>其他（心得、日記、美勞）</th><th style="width:15mm">做完</th></tr>'
                f'{days}</table>'
                f'<h2>開學前一天：收尾清單</h2><div style="column-count:2;column-gap:10mm">{bl}</div>'
                '<div class="tip"><b>每天同一個時間開始</b>，先做 15 分鐘再休息。真的做不完，讓孩子自己跟老師說明，不要代寫。</div>', more)


# ---------- 8. 紅包記帳表 ----------
def red_envelope():
    more = '零用錢預算線上練習：learn.chparenting.com/finance/allowance-budget'
    got = ''.join('<tr><td style="height:7.6mm"></td><td></td><td></td><td></td></tr>' for _ in range(5))
    jar = lambda t, d: (f'<div style="flex:1;border:1.3px solid #111;border-radius:3mm;padding:3mm 3.5mm;height:33mm"><b style="font-size:12.5pt">{t}</b>'
                        f'<div style="font-size:9.5pt;color:#333">{d}</div><div style="margin-top:6mm">＿＿＿＿＿＿ 元</div></div>')
    spend = ''.join('<tr><td style="height:7.6mm"></td><td></td><td></td><td class="c"><span class="box"></span>需要　<span class="box"></span>想要</td><td></td></tr>' for _ in range(7))
    return page('<h1>我的紅包記帳表</h1>'
                '<p class="name">姓名：<span class="line"></span>　<span class="line" style="min-width:16mm"></span> 年過年</p>'
                '<p class="hint">和爸爸媽媽一起填。錢記下來，就知道它去了哪裡。</p>'
                '<h2 style="margin-top:2mm">① 我收到的紅包</h2>'
                '<table><tr><th>誰給的</th><th style="width:30mm">多少錢</th><th>誰給的</th><th style="width:30mm">多少錢</th></tr>'
                f'{got}<tr><td colspan="3" style="text-align:right"><b>全部加起來</b></td><td></td></tr></table>'
                '<h2>② 分成三份（比例自己決定）</h2>'
                f'<div style="display:flex;gap:5mm">{jar("存起來", "短期不動。我想存到：")}{jar("可以花", "寒假或平常的小零用")}{jar("想分享", "買禮物給家人、捐出去")}</div>'
                '<p class="hint" style="margin-top:2.5mm">大人代管：＿＿＿＿＿＿ 元　存在：＿＿＿＿＿＿＿＿＿　用途：＿＿＿＿＿＿＿＿＿＿＿＿</p>'
                '<h2>③ 每次花錢記一筆</h2>'
                '<table><tr><th style="width:22mm">日期</th><th>買了什麼</th><th style="width:24mm">多少錢</th><th style="width:44mm">這是需要還是想要</th><th style="width:26mm">還剩多少</th></tr>'
                f'{spend}</table>'
                '<div class="tip"><b>一個月後一起看：</b>有沒有後悔買的東西？＿＿＿＿＿＿＿＿＿＿＿　下次想怎麼分？＿＿＿＿＿＿＿＿＿＿＿</div>', more)


# ---------- 9. 寒假 3C 使用約定表 ----------
def screen_agreement():
    more = '教育桌遊：learn.chparenting.com/board-games'
    rule = lambda t: f'<tr><td style="height:12mm;width:86mm"><b>{t}</b></td><td></td></tr>'
    rules = (rule('可以用哪些（平板、手機、電視、電動）') + rule('平常日每天可以用多久') + rule('春節（2/4～2/10）每天可以用多久')
             + rule('幾點以後不用') + rule('一定要先做完的事（例：今天的 40 分鐘）') + rule('不能用的地方（例：餐桌、床上）')
             + rule('時間到了，誰提醒、怎麼收'))
    week = ''.join(f'<tr><td class="c" style="height:8.6mm">第 {w} 週</td>' + ''.join('<td class="c"><span class="box" style="margin:0"></span></td>' for _ in range(7)) + '</tr>'
                   for w in (1, 2, 3))
    return page('<h1>寒假 3C 使用約定表</h1>'
                '<p class="name">2027 寒假 1/21（四）～2/10（三）　貼在客廳或冰箱上</p>'
                '<p class="hint">放假第一天全家坐下來一起填。數字由你們家自己決定，寫下來、兩邊都簽名，寒假中就照這張走。</p>'
                f'<table>{rules}</table>'
                '<h2>說好的事</h2>'
                '<div style="margin:0 0 2.4mm"><span class="box"></span>有做到約定的那一天，在下面的格子打勾。</div>'
                '<div style="margin:0 0 2.4mm"><span class="box"></span>沒做到的時候，我們說好：<span class="line" style="min-width:104mm"></span></div>'
                '<div style="margin:0 0 2.4mm"><span class="box"></span>大人也有約定（例：吃飯時不看手機）：<span class="line" style="min-width:84mm"></span></div>'
                '<div style="margin:0 0 2.4mm"><span class="box"></span>想改約定，可以在每週日晚上提出來一起討論。</div>'
                '<h2>每天有沒有做到</h2>'
                '<table><tr><th style="width:22mm"></th><th>四</th><th>五</th><th>六</th><th>日</th><th>一</th><th>二</th><th>三</th></tr>'
                f'{week}</table>'
                '<p class="hint" style="margin-top:2mm;font-size:9.5pt">第 1 週 1/21～1/27　第 2 週 1/28～2/3　第 3 週 2/4～2/10（春節）</p>'
                '<p style="margin-top:7mm">孩子簽名：<span class="line" style="min-width:42mm"></span>　　大人簽名：<span class="line" style="min-width:42mm"></span>　　日期：<span class="line"></span></p>'
                '<div class="tip">不知道不看螢幕要做什麼？先列三件不用螢幕也想做的事：<br>① ＿＿＿＿＿＿＿＿＿＿　② ＿＿＿＿＿＿＿＿＿＿　③ ＿＿＿＿＿＿＿＿＿＿</div>', more)


# ---------- 10. 寒假生活賓果 ----------
BINGO = ['讀完一本書，跟家人說書裡的一件事', '自己整理書包和書桌', '跳繩或跑步 15 分鐘', '背熟一排九九乘法（或做 10 題計算）', '幫忙洗一次碗',
         '寫一張卡片給家人或老師', '早上 8 點前起床，連續 3 天', '學 5 個新的英文單字，寫下來', '一整天不碰手機和平板', '幫忙準備一道菜',
         '到圖書館或書店看書 30 分鐘', '到公園或戶外走 30 分鐘', '我自己想做的一件事：', '畫一張寒假裡印象最深的畫面', '自己摺衣服、收衣服',
         '問長輩一個小時候過年的故事', '幫忙大掃除（擦窗戶或拖地）', '寫一則日記（5 句以上）', '玩一次桌遊或數獨', '查一個節慶習俗的由來，講給家人聽',
         '把壓歲錢記下來：收到多少、怎麼分', '連續 5 天晚上 10 點前睡覺', '教家人一件我在學校學到的事', '運動流汗 20 分鐘', '寒假作業在 2/3 前寫完']


def bingo():
    more = '線上練習題：learn.chparenting.com'
    assert len(BINGO) == 25
    cells = ''
    for r in range(5):
        cells += '<tr>' + ''.join(
            f'<td style="width:20%;height:34mm;vertical-align:top;padding:2.2mm 2.4mm;font-size:10.5pt;line-height:1.45;{"background:#f0f0f0;" if r * 5 + c == 12 else ""}">'
            f'<div style="height:23.5mm">{BINGO[r * 5 + c]}</div>'
            f'<div style="font-size:8pt;color:#555;border-top:1px dotted #888;padding-top:.8mm">完成日　　／　　簽名</div></td>' for c in range(5)) + '</tr>'
    return page('<h1>寒假生活賓果</h1>'
                '<p class="name">班級：<span class="line" style="min-width:20mm"></span>　座號：<span class="line" style="min-width:12mm"></span>　姓名：<span class="line"></span>　我的目標：連成 <span class="line" style="min-width:10mm"></span> 條線</p>'
                '<p class="hint">2027 寒假 1/21～2/10。做完一格寫上日期、請家人簽名。直、橫、斜連成一條線就算一條，做哪幾格自己選。</p>'
                f'<table style="table-layout:fixed">{cells}</table>'
                '<div class="cols" style="margin-top:4mm"><div class="tip" style="margin-top:0"><b>我連成了</b> ＿＿＿ 條線　<b>最喜歡的一格：</b>＿＿＿＿＿＿＿＿</div>'
                '<div class="tip" style="margin-top:0;flex:0 0 62mm"><b>家長簽名：</b></div></div>'
                '<p class="hint" style="margin-top:2.5mm;font-size:9pt">給老師：條數可以依年級調整，例如低年級 2 條、中年級 3 條、高年級 4 條；中間灰色那格讓孩子自己填。</p>', more)


# ---------- 11. 春節學習單 ----------
ZOD = '鼠牛虎兔龍蛇馬羊猴雞狗豬'
MATCH = [('春聯貼在門口', '祈求新的一年平安順利'), ('「福」字倒著貼', '「福倒了」聽起來像「福到了」'), ('元宵節吃湯圓', '圓圓的，代表團圓'),
         ('在天燈上寫字', '把願望寫上去，放上天空'), ('元宵節又叫小過年', '它是過年的最後一天')]
MATCH_RIGHT = [3, 0, 4, 1, 2]   # 右欄的排列（指向 MATCH 的意義）


def cny(answers=False):
    more = '台灣節慶線上 10 題：learn.chparenting.com/history-geo'
    letters = 'ABCDE'
    left = ''.join(f'<div style="margin:0 0 3.4mm">（　{letters[MATCH_RIGHT.index(i)] if answers else "　"}　）{i + 1}. {MATCH[i][0]}</div>' for i in range(5))
    right = ''.join(f'<div style="margin:0 0 3.4mm">{letters[k]}. {MATCH[j][1]}</div>' for k, j in enumerate(MATCH_RIGHT))
    blanks = {1, 3, 5, 7, 8, 10}
    zod = ''.join(f'<td class="c" style="height:11mm;font-size:14pt;{"color:#c00;font-weight:700;" if (answers and i in blanks) else ""}">{"" if (i in blanks and not answers) else ZOD[i]}</td>' for i in range(12))
    num = ''.join(f'<th>{i + 1}</th>' for i in range(12))
    a = (lambda t: f'<b style="color:#c00">{t}</b>') if answers else (lambda t: '＿＿＿＿＿')
    fill = [f'元宵節是農曆正月 {a("十五")} 日。', f'元宵節的三個習俗：吃 {a("湯圓")}、賞 {a("花燈")}、猜 {a("燈謎")}。',
            f'有名的天燈節在新北市 {a("平溪")} 區。', f'2027 年的農曆新年（2 月 6 日）開始是生肖 {a("羊")} 年，前一年是 {a("馬")} 年。']
    fl = ''.join(f'<li>{x}</li>' for x in fill)
    title = '春節學習單　解答' if answers else '春節學習單：春聯、元宵和十二生肖'
    tail = ('<div class="tip"><b>第四大題</b>沒有標準答案。吉祥話例：平安、健康、學業進步、闔家團圓、心想事成。</div>' if answers else
            '<h2>四、我的春聯和願望</h2>'
            '<div class="cols"><div style="flex:0 0 46mm"><div style="width:27mm;height:27mm;border:2px solid #111;transform:rotate(45deg);margin:7mm auto 0"></div>'
            '<p class="hint" style="text-align:center;margin-top:8mm;font-size:9.5pt">寫一個字（例：福、春）</p></div>'
            '<div><p style="margin:1mm 0 3mm">我想寫的吉祥話（四個字）：<span class="line" style="min-width:52mm"></span></p>'
            '<p style="margin:0 0 3mm">我想貼在：<span class="line" style="min-width:40mm"></span>　因為：<span class="line" style="min-width:38mm"></span></p>'
            '<p style="margin:0 0 3mm">如果放天燈，我會寫的願望：</p><p style="margin:0 0 3mm"><span class="line" style="min-width:118mm"></span></p>'
            '<p style="margin:0"><span class="line" style="min-width:118mm"></span></p></div></div>')
    return page(f'<h1>{title}</h1>' + ('' if answers else NAME) +
                '<h2 style="margin-top:2mm">一、連連看：習俗和它的意思</h2><p class="hint" style="margin-bottom:2mm">把右邊的代號填進左邊的括號。</p>'
                f'<div class="cols"><div>{left}</div><div>{right}</div></div>'
                '<h2>二、十二生肖排排看</h2><p class="hint" style="margin-bottom:2mm">把空格裡的生肖填上去。</p>'
                f'<table><tr>{num}</tr><tr>{zod}</tr></table>'
                f'<p style="margin:3mm 0 0">我的生肖是 ＿＿＿＿，家人的生肖：＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿</p>'
                f'<h2>三、填填看</h2><ol class="q">{fl}</ol>' + tail, more)


ITEMS = {
    'continents-oceans-worksheet': continents,
    'winter-break-21-day-plan-2027': winter,
    'back-to-school-7-day-checklist-2027': back_to_school,
    'gept-elementary-10-day-sprint-2027-01': gept,
    'music-staff-paper-note-practice': music,
    'english-dictation-sheet-20': lambda: gept('dictation'),
    'winter-break-life-bingo-2027': bingo,
    'lunar-new-year-worksheet': lambda: cny() + cny(True),
    'winter-homework-7-day-countdown': homework_countdown,
    'red-envelope-money-record': red_envelope,
    'winter-break-screen-time-agreement-2027': screen_agreement,
}


def build(key):
    html = f'<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>{key}</title><style>{CSS}</style></head><body>{ITEMS[key]()}</body></html>'
    OUT.mkdir(parents=True, exist_ok=True)
    PREV.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        src = pathlib.Path(td) / f'{key}.html'
        src.write_text(html, encoding='utf-8')
        pdf = OUT / f'{key}.pdf'
        subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf}', src.as_uri()],
                       check=True, capture_output=True)
        png = pathlib.Path(td) / 'p.png'
        subprocess.run(['sips', '-s', 'format', 'png', str(pdf), '--out', str(png)], check=True, capture_output=True)
        subprocess.run(['sips', '-Z', '900', '-s', 'format', 'jpeg', '-s', 'formatOptions', '70', str(png), '--out', str(PREV / f'{key}.jpg')],
                       check=True, capture_output=True)
    print('ok', pdf.relative_to(ROOT), pdf.stat().st_size)


if __name__ == '__main__':
    for k in (sys.argv[1:] or ITEMS):
        build(k)
