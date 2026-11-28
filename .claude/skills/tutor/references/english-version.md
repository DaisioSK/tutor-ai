# 英文版：每份交付文件都带一份英文

本 skill 用中文开发，写作规范也按中文写；对外英文是默认语言。所以做法是：**先按全部规范写出中文版，过完中文版的门禁，再从它译出英文版**。中文版是源头，英文版是它的忠实译本，不另起炉灶。

## 哪些文件要出英文版

| 命令 | 中文版（源头） | 英文版 |
|---|---|---|
| scan | `course-outline.md`、`mental-model.md` | `course-outline.en.md`、`mental-model.en.md` |
| story | `teach/`（全部 .md）+ `teach/full-story.pdf` | `teach.en/`（同名 .md）+ `teach.en/full-story.pdf` |
| exam-prep | `exam-prep/`（全部 .md）；写进 `teach/` 的 `exam-keyword-index.md` | `exam-prep.en/`；`teach.en/exam-keyword-index.md` |
| cheatsheet | `cheatsheet/`（全部 .md）+ PDF | `cheatsheet.en/`（同名 .md）+ 同名 PDF |
| assignment N | `assignment{N}/teach/` + PDF | `assignment{N}/teach.en/` + PDF |
| assignment N prep | `assignment{N}/prep/` + PDF | `assignment{N}/prep.en/` + PDF |
| map | `knowledge-graph.md` | `knowledge-graph.en.md`（图片 `knowledge-graph.png` 不重画） |

- 目录型交付放进同级的 `<目录>.en/`，层级不变，所以 `../raw/figures/…` 这类相对路径在英文版里照样能用。
- 不出英文版的：`raw/`、`concepts.json`、`coverage-audit.md`、`lecture-flow/`、`questions-log.md` 这些工作文件。
- 只在对话里回答的命令（teach、quiz、check、自然提问）不写文件，直接用用户的语言回答（见 SKILL.md「语言」）。
- 将来如果哪个命令产出 HTML：只出一份，页面右上角放 EN / 中文 切换按钮，默认英文；不要拆成两个 HTML 文件。

## 什么时候做

命令的中文版全部写完、它自己的门禁（`verify_teach.py`、cheatsheet 编译门禁等）通过之后，作为这个命令的最后一步。中文版之后又改了，对应的英文版要重译那几份文件，再过一次下面的门禁。

## 怎么译

文件多时，每 1–3 份派一个 agent 并行。每个 agent 拿到的要求就是下面这份清单，外加源文件路径和目标路径。

**保持不动（逐字保留）**
- 编号和引用：`§N`、`Arc N`、`KP-X.Y`、课件页码 `L2 p19`、文件名、链接和图片的路径。
- 公式：`$…$`、`$$…$$` 里的内容一个字符不改。
- 代码块：代码不改，只译注释和字符串里给人看的中文。
- 提示块开头的 emoji（🧭 🧩 💡 ☕ 🔍 ⚠️ 🎓 📌 📏 🎯 📎 📍 ✅ ▶ 等），位置和顺序不变：编译器靠它们给提示块上色、加标签。

**结构一一对应**
- 标题的层级和数量不变；表格的行数不变；mermaid 图只译标签文字，节点 id 和 `§N` 不变。
- 不增、不删、不合并、不摘要。中文版每一段在英文版里都有对应的一段。

**几处固定写法**
- 课件原图的图注以 `Slide p<页码> · ` 开头（中文版是 `课件 p<页码> · `）。编译器靠它判断是不是课件原图。
- 「必须带走的 N 条」译成 `Must take away: N points`。
- 中文版的「中文术语 (English Term, ABBR)」只留英文：`Virtual Memory (VM)`。
- 课件本身是中文时，引用课件原话的地方保留原文，后面括号给英文译文。

**文风**：自然的英文教学文风，写给聪明但时间紧的学生；不用直译腔，不用 "Let's dive in" 这类套话。

## 门禁

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/check_en.py <中文文件或目录> <英文文件或目录>
```

它查：缺文件，标题、编号、页码、图片、链接、代码块、表格、公式、提示块 emoji 是否一一对应，代码和公式之外有没有剩下的中文，英文是不是短得可疑（可能被压缩）。有 FAIL 就改英文版，改到通过。课件本身是中文、要保留原话引用的，用 `--allow-cjk <字数>` 放行，并在交付时说明。

## 编 PDF

英文版用同一个编译器加 `--lang en`，封面、目录、提示块标签就换成英文：

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/compile_story_pdf.py output/{课程名}/teach.en --lang en
python3 ${CLAUDE_SKILL_DIR}/scripts/compile_cheatsheet_pdf.py output/{课程名}/cheatsheet.en output/{课程名}/cheatsheet.en/{同名}.pdf --lang en
```

作业的 `teach.en/`、`prep.en/` 同理（prep 再加 `--prep`）。编完照中文版的做法抽看几页渲染效果。

## 交付时告诉用户

两份都在哪、英文版门禁的结果；有 `--allow-cjk` 放行的，说明放了多少、为什么。
