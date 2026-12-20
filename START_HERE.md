# START HERE — 本地可运行 → 批量安全上线

仓库根目录 = `WORKDIR`。**先自检、再 dry-run、再 local-only；未授权不部署、不推送。**

## 主路径

| 路径 | 用途 |
|------|------|
| `skill/premium-site-builder/scripts/` | 引擎 / 门禁 / pipeline |
| `scripts/` | 仓库入口：样例、自检、批量调度 |
| `scripts/build/` | 历史批次对照，**不要**当主入口 |

配置一律读根目录 `config.json`（模板见 `config.example.json`）。

## 0. 准备配置

```powershell
copy config.example.json config.json
# 编辑 config.json：本地可先用假 IP；正式部署再填 server / 统计 / Bing / CF
```

Python（本机示例）：`C:\Users\kimjo\.local\bin\python3.12.exe`  
或写入 `config.json` → `local.python`。

```powershell
$PY = "C:\Users\kimjo\.local\bin\python3.12.exe"
```

## 1. 单站抽检（三类各 1 套）

```powershell
& $PY scripts\make_type_sample.py --type drama --template-index 1 --build-check
& $PY scripts\make_type_sample.py --type video --template-index 1 --build-check
& $PY scripts\make_type_sample.py --type comic --template-index 1 --build-check
```

预览目录：`samples/<type>_spot/build/`

## 2. 上线前自检（只读）

```powershell
& $PY scripts\preflight_check.py
& $PY scripts\preflight_check.py --check-dns
& $PY scripts\preflight_check.py --check-remote
```

检查项：`config.json` 必填、SSH 密钥是否存在、域名表格式/重复；可选 DNS A 记录、SSH/Nginx/站点目录可写。

## 3. 批量调度（构建 ≠ 部署 ≠ 推送）

域名表：`data/domains.txt`  
格式：`prefix|根域` 或 `prefix|根域|关键词|配词...`（`ai`=短剧，`www`/`hk`=视频，`mh`=漫画）

### 3.1 只预览分配（推荐先跑）

```powershell
& $PY scripts\batch_run.py --batch demo3 --dry-run
```

产出：`建站批量/batch_demo3/plan.json`（不写站点、不连服务器、不改台账）

### 3.2 本地批量渲染 + 门禁（仍不部署）

```powershell
& $PY scripts\batch_run.py --batch demo3 --local-only
```

单站失败不中断整批；汇总见 `建站批量/batch_demo3/local_report.json`。

### 3.3 部署 / 推送（需操作员明确授权后再做）

```powershell
# 部署
& $PY skill\premium-site-builder\scripts\pipeline\deploy_batch_par.py --batch demo3
# 推送（验收通过且同意后）
& $PY skill\premium-site-builder\scripts\pipeline\indexnow.py --batch demo3
```

## 4. 模板 / 词库 / 素材维护

```powershell
& $PY scripts\generate_template_skeletons.py --types video,comic --count 50
& $PY scripts\init_keywords_and_assets.py
```

当前实体模板各 50 套：`templates/独立模板_300/{AI短剧,视频,漫画}精品独立站/`

## 5. 相关文档

- 铁律：`docs/00_铁律.md`
- 新建站：`docs/01_新建站流程.md`
- **新站默认做单页落地站**（2026-12-19 起）：规则见 `.claude/skills/premium-site-builder/SKILL.md` 第 13 节；只有明确要内页时才做多页站
- **单页站批量默认用 V2 拼站程序**（2026-12-20 起）：`tools/onepage_v2/`（Node.js，@ 和 www 两个不同的站，标题 15~20 字、描述 50~70 字、重复率 <10%），用法和收进仓库时改过的地方见 SKILL 第 13.1 节
- 技能说明：`skill/premium-site-builder/SKILL.md`
