# ldr-screenwriter

一个用于创作 **「爱死机」(Love, Death & Robots) 式中文叙事短片**的 Claude/Codex **Skill**,把"想法 → 故事草稿 → 完整剧本 → 配音"做成一条可分阶段调用、可持续扩展的流水线。

> 第一原则:**讲好一个能让观众一口气看完的故事**。时长服务故事,吸引力高于一切。

## 阶段流水线(可分别调用)

技能会根据你的话**自动路由**到对应阶段;你也可以直接点名某个阶段:

| 阶段 | 做什么 | 怎么触发 |
| --- | --- | --- |
| **① storydraft** 故事草稿 | 故事概要段落 + 节拍表(秒数+吸引点) + 提问与可改方向 + 吸引力自检,然后停下等你改 | "帮我写个 3 分钟爱死机短片""给我个故事草稿/节拍表" |
| **② screenplay** 完整剧本 | 把(改好的)概要+节拍表展开成全中文传统格式剧本 + 吸引力/时长/扎人三道自检 | "这版可以,写成完整剧本""把这个剧本扩写出来" |
| **③ voicecast** 语音 casting | 抽角色/旁白 → 配音 cast sheet(音色/年龄/语速/情绪)→ Boson Higgs Audio TTS 生成试音 → 按角色迭代 | "给角色配音/生成语音/试音/选声音" |

默认从 ① 开始、逐阶段推进、每段做完停下等确认。说"直接给完整剧本"可跳到 ②。

## 设计要点(爱死机 DNA)

- **吸引力优先**:每 5-10 秒至少命中一个维度——奇观/情境氛围/趣味、悬念("到底怎么回事")、推进力("接下来会发生什么");闷场用"外插花"救。
- **反转靠误导、不靠藏;且不是越多越好**:一个干净反转通常就够,每个反转要有足够篇幅用画面讲清(看懂 > 炫技)。
- **赌注钉死在具体细节**、**胁迫式两难**、**结尾规则前面埋**(plant & payoff)。
- **时长服务故事**:目标时长是弹性起点,为讲好故事可偏离并说明。

## 目录结构

```
ldr-screenwriter/
├── SKILL.md              # 编排器:第一原则 + 爱死机 DNA + 阶段路由
├── references/
│   ├── storydraft.md     # 阶段一
│   ├── screenplay.md     # 阶段二(格式规范 + 三道自检)
│   ├── voicecast.md      # 阶段三(语音流程/适配/同意安全)
│   ├── craft.md          # 共享技法手册
│   ├── example.md        # 分阶段范例
│   └── boson_higgs_tts.md# Boson TTS API 与控制标签参考
├── scripts/
│   ├── extract_dialogue.py   # 从剧本抽角色(第一遍)
│   └── boson_tts.py          # 调 Boson Higgs Audio TTS(仅标准库)
└── evals/evals.json      # 测试用例
```

## 安装

把本目录放进 Claude Code 的技能目录(如 `~/.claude/skills/ldr-screenwriter/`),或作为插件技能加载。

## 语音阶段配置(BOSON_API_KEY)

阶段三需要 Boson Higgs Audio 的 API key:

```bash
cp .env.example .env      # 然后把 .env 里的 key 换成你自己的
# 或直接 export BOSON_API_KEY="bai-..."
```

生成试音:

```bash
python3 scripts/boson_tts.py \
  --env .env \
  --input "<|style:whispering|><|emotion:fear|>姑娘,别回头。" \
  --output outputs/role_001_v1.mp3
```

> ⚠️ **绝不要提交 `.env` 或任何真实 key**(已在 `.gitignore` 中忽略)。
> ⚠️ **同意与安全**:只克隆你本人或已明确授权的声音,不冒充未授权真人/名人。详见 `references/voicecast.md`。

## 状态

持续开发中。计划中的后续阶段:**shotlist(分镜表)、colorscript(调色脚本)、shotprompt(图生视频提示词)**,沿同一流水线挂新模块。

语音能力基于并整合自 [Boson AI Higgs Audio](https://github.com/boson-ai/higgs-audio)。
