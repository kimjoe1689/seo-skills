# 内容清单（content.json）格式

AI 写好内容后存成 content.json，封面/媒体放在同目录（或用 --assets 指定根目录），路径写相对路径。

```json
{
  "line": "完整关键词原行（含 | 分隔的全部字段）",
  "name": "站名（通常用主词）",
  "domain": "www.example.com",
  "theme": "简短主题（标题 = line-theme）",
  "desc": "必须以完整原行开头，再接自然描述",
  "intro": "首页导语，≥150汉字，可用空行分段",
  "kicker": "可选，首屏小标签",
  "year": "2026",
  "topics": [ {"name":"专题名","desc":"说明","item_ids":["a01","a02","a03","a04"]} ],
  "channels": [
    {
      "name": "频道名", "slug": "小写字母数字横线", "desc": "频道说明",
      "items": [
        {
          "id": "小写字母数字横线，全站唯一",
          "title": "作品标题（全站不重复）",
          "cover": "covers/a01.png",
          "summary": "一句话概述",
          "body": "原创正文≥380汉字，空行分段",
          "tags": ["至少2个"],
          "date": "2026-10-29",
          "media": "视频站可选：videos/a01.mp4",
          "episodes": [ {"label":"第1集","media":"eps/a01_1.mp4","text":"可选分集说明"} ],
          "chapters": [ {"label":"第1话","pages":["pages/a01_1_1.png"],"text":"可选"} ]
        }
      ]
    }
  ]
}
```

- video：`media` 可选；有就生成 `<video>`，没有只显示封面，不宣称可播放
- drama：每条内容 `episodes` ≥4，每集 `media` 必须存在
- comic：每条内容 `chapters` ≥4，每章 `pages` 非空且图片存在
- topics 可省略，省略时用前3个频道自动做专题
- 标签出现在 ≥4 条内容时自动生成标签页，不足4条的标签只显示不生成页面
- 原行字段(按 | 或逗号拆分)的每个词都必须作为标签出现在 ≥4 条内容里(建议每条内容都带全部字段)，否则校验失败；每条内容还应带所在频道名和1到2个画面话题词；相关搜索与顶部导航取 原行字段→频道名→话题词 的前几个

## build_site.py 做的事

校验（不过就中止）→ 渲染首页/全部/频道页/标签页/每条详情页/分集页或章节页 → 生成 sitemap.xml、robots.txt、og 元信息 → 复制封面和媒体。
所有页面 title、H1、description、og 都以完整原行开头；日期只用清单里的真实日期，不显示播放量/评分。

## 命令

```
python scripts/build_site.py --content D:\work\site1\content.json --type video --template-index 17 --out D:\work\site1\build
python scripts/check_site.py --site D:\work\site1\build --line "完整原行" --type video
```
`--template-index` 对应 `独立模板_300` 里同类型的编号（1-100），可在 预览.html 里先挑好。输出目录必须为空，不会覆盖已有内容。
