# -*- coding: utf-8 -*-
"""从 05-数据/*.json 生成 04-拆解库/样本总表.md
用法：python gen_table.py   （在仓库根目录执行）
"""
import json
import statistics
import os

# 品牌商单关键词：只在文案话题标签里出现品牌/产品名时判定为商单。
# 注意：平台活动话题（如 #真财实学计划、#人生有底气、#APEC）不算商单。
AD_KW = ['阿维塔', '华境', '长安', '俊小白', '元祖', '进博会', 'TCL',
         '华为乾崑', '极狐', '奇瑞', '欧莱雅', '黄金配置', '豆包', '京东延保']

ACCOUNTS = [
    ('一鸣财经', 'yiming.json'),
    ('温义飞的急救财经', 'wenyifei.json'),
]

# 已有全文转写的作品 id
HAS_TRANSCRIPT = {
    '7585401804725194038', '7583543254626241829',
    '7651296062527032582', '7712496648567524659',
    '7668923410369629474', '7709052271576780083',
}

LIN = [  # 林清许 6 条样本（2026-12-10 抓取），字段：时长 点赞 转/赞 藏/赞 类型 标题
    ('10:42', 4691, 46.8, 11.0, '表达型（争议）', '地铁安检'),
    ('7:12', 39371, 39.1, 18.4, '表达型', '延迟满足'),
    ('5:39', 6119, 22.0, 22.7, '平衡型', '外汇杠杆'),
    ('7:34', 8101, 21.8, 21.4, '平衡型', '人民币升值'),
    ('6:47', 6195, 20.2, 30.8, '工具型', '存钱理财'),
    ('7:03', 3059, 12.7, 24.8, '工具型（弱）', '卖成功方法'),
]


def load(name):
    rows = []
    for a in json.load(open(os.path.join('05-数据', name), encoding='utf-8')):
        desc = a.get('desc') or ''
        rows.append(dict(
            aid=a['aweme_id'],
            dur=(a.get('duration') or 0) / 1000,
            digg=a.get('digg') or 0,
            share=a.get('share') or 0,
            coll=a.get('collect') or 0,
            cmt=a.get('comment') or 0,
            desc=desc,
            ad=any(k in desc for k in AD_KW),
        ))
    return rows


def mmss(s):
    s = int(s)
    return '%d:%02d' % (s // 60, s % 60)


def rate(x, y):
    return x / y * 100 if y else 0.0


def summary_line(label, rows):
    nat = [r for r in rows if not r['ad'] and r['digg']]
    ad = [r for r in rows if r['ad'] and r['digg']]
    ns = sorted(rate(r['share'], r['digg']) for r in nat)
    as_ = sorted(rate(r['share'], r['digg']) for r in ad) or [0]
    nd = [r['dur'] for r in nat]
    return '| %s | %d | %d | %d | %s–%s | %s | %.0f%% | %.1f%%–%.0f%% | %.0f%% | %.1f%%–%.0f%% |' % (
        label, len(rows), len(ad), len(nat),
        mmss(min(nd)), mmss(max(nd)), mmss(statistics.median(nd)),
        statistics.median(ns), min(ns), max(ns),
        statistics.median(as_), min(as_), max(as_))


def detail_table(label, rows):
    out = ['### %s（%d 条）' % (label, len(rows)), '',
           '| 时长 | 点赞 | 转发 | 收藏 | 评论 | 转/赞 | 藏/赞 | 商单 | 标题 | 转写 |',
           '|---|---|---|---|---|---|---|---|---|---|']
    for r in sorted(rows, key=lambda x: -x['digg']):
        title = r['desc'].split('#')[0].strip()[:30]
        out.append('| %s | %s | %s | %s | %s | %.1f%% | %.1f%% | %s | %s | %s |' % (
            mmss(r['dur']), format(r['digg'], ','), format(r['share'], ','),
            format(r['coll'], ','), format(r['cmt'], ','),
            rate(r['share'], r['digg']), rate(r['coll'], r['digg']),
            '商单' if r['ad'] else '', title,
            '✅' if r['aid'] in HAS_TRANSCRIPT else ''))
    return out


def main():
    data = [(label, load(f)) for label, f in ACCOUNTS]
    L = ['# 样本总表：三个号 46 条作品互动数据', '',
         '> 由 `06-工具/gen_table.py` 从 `05-数据/*.json` 生成，**不要手改**，改脚本后重跑。',
         '> 抓取日 2026-12-13，是抓取时点的快照，数字会随时间变化。',
         '> 商单按文案话题标签里的品牌词判定（词表见文末），平台活动话题不计。',
         '> **转/赞 = 转发数 ÷ 点赞数**。这是本方法论的核心指标：转发代表观众拿它替自己说话，收藏代表观众留着以后用。',
         '']
    L += ['## 一、汇总', '',
          '| 账号 | 总条数 | 商单 | 自然内容 | 时长区间(自然) | 时长中位 | 转/赞中位 | 转/赞区间 | 商单转/赞中位 | 商单区间 |',
          '|---|---|---|---|---|---|---|---|---|---|']
    for label, rows in data:
        L.append(summary_line(label, rows))
    lin_nat = sorted(x[2] for x in LIN)
    L.append('| 林清许（像素经济学，仅 6 条样本） | 18 | — | 6 条已测 | 5:39–10:42 | 约 7:00 | %.0f%% | %.1f%%–%.1f%% | — | — |'
             % (statistics.median(lin_nat), min(lin_nat), max(lin_nat)))
    L += ['', '林清许只抓了 6 条（主页共 18 条），明细见 `01-写法/02-账号级规律验证_林清许6条.md`。', '']
    for label, rows in data:
        L += ['## ' + ('二' if label == '一鸣财经' else '三') + '、' + label, '']
        L += detail_table(label, rows)
        L += ['']
    L += ['## 四、林清许（6 条样本）', '',
          '| 时长 | 点赞 | 转/赞 | 藏/赞 | 类型 | 标题 | 转写 |', '|---|---|---|---|---|---|---|']
    for t, dg, sr, cr, typ, title in sorted(LIN, key=lambda x: -x[1]):
        has = '✅' if t in ('10:42', '5:39', '7:34', '6:47', '7:03') else ''
        L.append('| %s | %s | %.1f%% | %.1f%% | %s | %s | %s |' % (
            t, format(dg, ','), sr, cr, typ, title, has))
    L += ['', '## 五、怎么读这张表', '',
          '1. **先剔商单再学。** 商单转/赞 0.7%–6%，自然内容 6.9%–90%。商单的钩子是软的，因为要过甲方。',
          '2. **转发率高 ≠ 播放量大。** 地铁安检转发率 46.8% 全账号最高，点赞却最低（10 分钟 + 沉重议题拉低完播）。',
          '3. **收藏率高 ≠ 涨粉。** 林清许收藏率最高、转发率最低：内容被存下但没被转出去，所以不扩散。',
          '4. **时长是门槛。** 三个号没有一条 60–90 秒。4–7 分钟是这条赛道的实际主力时长。',
          '5. **点赞绝对值不能跨号比。** 粉丝基数不同，能横向比的只有转/赞、藏/赞这类比率。',
          '', '## 附录：商单判定关键词', '',
          '`' + '` `'.join(AD_KW) + '`', '',
          '早期笔记把温义飞商单记为 6 条，本表重判为 8 条（补入「黄金配置」「京东延保」）。', '']
    open('04-拆解库/样本总表.md', 'w', encoding='utf-8').write('\n'.join(L))
    print('ok ->', '04-拆解库/样本总表.md')


if __name__ == '__main__':
    main()
