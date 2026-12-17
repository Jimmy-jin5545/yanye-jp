# 言叶 · 日语背单词

一个**零构建、离线可用**的日语背单词工具：双击一个 HTML 就能背，也能打成 Android App 装进手机。
名字取自日语「言葉（ことば）」——语言、话语。

- 词库：**N5 700 词 + N4 600 词 = 1300 词**，共 **13,346 条例句**
- 每个词带：读音、音调、释义、按使用频率分配的例句、逐词解释、常见搭配、相关词、动词/形容词变形表
- 语音：离线音频包（可不装），句子与单词都能点着听
- 账号：一人一个数据文件，换手机复制文件即可迁移

## 快速开始

**网页版（推荐先试）**

直接用浏览器打开 `日语背单词原型.html`。
所有数据都在 `data/*.js` 里，页面用 `<script src>` 加载——不需要 Node、不需要打包、不需要服务器。

**Android 版**

到 [Releases](../../releases) 下载 `言叶.apk` 安装。App 是 WebView 外壳，功能与网页版一致，另外：

- 竖屏锁定
- 学习数据存 `Android/data/<包名>/files/users/<账号名>.json`，可导出到手机 Download 目录

## 怎么用

1. 首页点「学习」开始今日新词，点「复习」过到期的词
2. 卡片正面只有词——**先自己回想，再点「认识／不认识」翻面**，不许偷看
3. 背面：释义、例句（`‹ ›` 翻句）、常见搭配、相关词、变形表，**例句里的每个词都能点开**看读音与用法
4. 答对要连对若干次才算掌握；答错的词会随机插回队列第 3–7 位，当天再见一次
5. 复习按艾宾浩斯间隔推进：当天第一次复习要连对 2 次，之后的档位连对 1 次即过

## 目录结构

```
日语背单词原型.html   页面本体：结构 + 样式 + 全部逻辑（约 620 KB）
data/                 词库数据，页面用 window.__DATA_x 取用
  lex_n5.js           N5 词条（700）
  lex_n4.js           N4 词条（600）
  lex.js              早期补充词条
  gloss.js            逐词解释（例句里的每个词）
  exbank.js           早期例句池
  relkana.js          相关词读音补充（107 条）
spec.md               词库标准 v2：一个词条该有什么、例句怎么配比
progress.md           词库扩建台账（按批次记录补了哪些词）
gen/                  开发期工具脚本（体检、查重、补词、语音合成）
build/                APK 打包工程：清单、MainActivity、图标、构建脚本
wall/                 主题壁纸
v/                    语音包（不进仓库，可用 gen/gen_voice.py 重新生成）
```

## 词库标准（摘要）

完整版见 `spec.md`。核心是「一个词一条，例句撑起用法」：

- 例句数量按使用频率给：常用动词 5–6 句，普通词 3–4 句；同一词的例句要覆盖多种变形
- **每条例句都要有逐词解释**，解释要贴合该句语境，不能是词典释义的复制
- 必填：读音（假名）、音调、释义、词性、等级
- 强建议：常见搭配、相关词、变形表（动词与形容词由规则自动生成）

`python gen/check.py` 会按标准体检：例句总数、形态标注、逐词解释缺口、重复句。

## 语音（可选）

仓库不含音频。需要本地生成：

```bash
pip install edge-tts av
python gen/miss_list.py     # 扫出缺音频的句子 -> gen/miss_sents.json
python gen/gen_voice.py     # 合成到 v/
```

音色 `ja-JP-NanamiNeural`，24 kbps 单声道 mp3，文件名是句子的 FNV-1a 哈希（base36），页面按同一算法取。
没有音频时 App 照样能用，只是点喇叭没声音。

## 自己打包 APK

需要 JDK 17 与 Android build-tools（本例用 34）。`build/` 里是清单、`MainActivity.java`、图标与脚本。

1. 自己生成签名（**不要把 keystore 提交到仓库**）：
   ```bash
   keytool -genkey -v -keystore app.jks -alias JPWORD -keyalg RSA -keysize 2048 -validity 10000
   ```
2. `aapt2 compile --dir res -o res.zip`
3. `aapt2 link -o base.apk -I android.jar --manifest AndroidManifest.xml -R res.zip --java gen --min-sdk-version 24 --target-sdk-version 34 --auto-add-overlay`
   **注意**：不要用 `-A assets` 打包 assets。Windows 上它会把 19491 个 mp3 写成 `assets\v\xxx.mp3` 这种反斜杠条目，Android 读不到。正确做法是先用 zip 写入正斜杠路径（见 `build/mkapk.py`）。
4. `javac -source 8 -target 8 -classpath android.jar` → `d8` 出 `classes.dex`
5. `python build/mkapk.py` 组包 → `zipalign -p 4` → `apksigner sign`

`build/build.ps1` 是旧流程，其中 `-A assets` 那一步就是上面说的坑，仅供参照。

## 开发工具链（`gen/`）

| 脚本 | 作用 |
|---|---|
| `check.py` | 按 spec 体检全库（例句数、形态、缺口、重复） |
| `audit_lex.py` | 同上，额外输出按词性的配额报告 |
| `has.py` / `dupfind.py` | 查某词是否已收录 / 查重复词条 |
| `show_word.py` | 打印某个词条的完整原文 |
| `apply_exs.py` | 把新词条 JSON 注入对应词库（按等级写进 `data/lex_n*.js`） |
| `miss_list.py` + `gen_voice.py` | 找音频缺口并合成 |
| `progress_report.py` / `lv_report.py` | 进度与分级报表 |

`audit_lex.py`、`progress_report.py`、`lv_report.py` 需要在真实浏览器里跑页面统计，靠环境变量 `SHOT_PY` 指向一个无头渲染脚本（本项目开发时用的是基于 Chrome DevTools 协议的 `shot.py`：`python shot.py <html> --eval-file <js> --only mobile <png>`，并在 stdout 打印 `eval: <json>`）。其余脚本纯 Python，直接能跑。

## 数据与版权

- **代码**：MIT
- **词库、例句、解释**：均为本项目自撰，**不是 JLPT 官方题目**，也不来自任何词典的转录；例句里的动漫/日剧语气为原创仿写。转载或再分发请署名，商用请联系作者
- `wall/` 里的壁纸为 AI 生成
- 「言叶」仅作项目名，与任何机构无关

## 进度与路线

已完成：N5 全量按 v2 标准整理、N4 扩到 600 词、形容词与动词变形表全覆盖、相关词读音全覆盖、账号与复习调度、离线语音、APK 打包。

待办：

- N3 词库
- 「常见搭配」补全（现有 639 个词缺，其中名词 317）
- 「相关词」补全（143 个词缺）
- 例句振り仮名（逐字注音，需要离线分词 + 人工校对）
