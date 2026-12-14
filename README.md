# Safe Fitness And Nutrition Coach

A virtual coaching team for training, nutrition and safe movement, built for people with spine or joint limits. Outputs an HTML plan with a photo per exercise.

![license](https://img.shields.io/badge/license-MIT-green) ![language](https://img.shields.io/badge/language-AR-orange) ![format](https://img.shields.io/badge/format-Agent%20Skill%20(SKILL.md)-blue) ![secrets](https://img.shields.io/badge/secrets-gitleaks%20scanned-brightgreen)

> **Not medical advice.** With back, joint or heart problems, show the plan to your doctor or physiotherapist first.

## What this is

An **Agent Skill**: a `SKILL.md` file with instructions, plus helper files (`references/`, `scripts/`, `assets/`). It follows the open [Agent Skills](https://agentskills.io) format, so it works with any AI agent or LLM, not one vendor. The agent loads it only when your request matches. The skill's instructions are written in Arabic; the agent answers in your language.

## Features

- Screens for dangerous symptoms before any training advice.
- Analyzes your situation, then sorts exercises into allowed, allowed with changes, and stopped (great for injuries such as back problems).
- Builds a progressive training plan and a nutrition plan.
- Delivers the program as a clean HTML page, and adjusts it as you report progress.

## Example prompts

Just ask in plain language, in any language. For example:

> Build me a 3-day gym plan, I have a lower-back disc problem

> I want to lose 8 kg, make me a nutrition plan

> My knee hurts when I squat, what should I change?

## What you get

A personal program page with exercises, progression and nutrition.

## Install

**Any coding agent** (Claude Code, OpenAI Codex, Gemini CLI, Cursor, GitHub Copilot, Windsurf and more), one command:

```bash
npx skills add ahmadabushaar/safe-fitness-and-nutrition-coach-Skill
```

**Manually:** clone this repo into your agent's skills folder, for example:

```bash
git clone https://github.com/ahmadabushaar/safe-fitness-and-nutrition-coach-Skill.git ~/.claude/skills/ai-coach   # Claude Code
git clone https://github.com/ahmadabushaar/safe-fitness-and-nutrition-coach-Skill.git .agents/skills/ai-coach     # Codex and other agents (project folder)
```

**Claude.ai / Claude Desktop:** download this repo as ZIP and upload it under *Settings → Capabilities → Skills*.

**Any chat LLM** (ChatGPT, Gemini, Mistral, local models): paste `SKILL.md` into the system prompt or custom instructions, and attach the files from `references/` when the instructions point to them.

## Before you run it

This skill includes scripts in `scripts/`. Read them before use, like any code you download. See [SECURITY.md](SECURITY.md).

## License

MIT. Exercise photos in `assets/exercise-db` come from [yuhonas/free-exercise-db](https://github.com/yuhonas/free-exercise-db) (Unlicense, public domain).

<div dir="rtl">

## بالعربي

مدرب رياضة وتغذية آمن: بيراعي الإصابات، بيفرز التمارين المسموحة والممنوعة، وبيطلعلك برنامج كامل بصفحة HTML.

هاي سكل (Agent Skill) بتشتغل مع أي وكيل ذكاء اصطناعي أو أي LLM، مو بس Claude. ركّبها بأمر واحد: `npx skills add ahmadabushaar/safe-fitness-and-nutrition-coach-Skill`، أو انسخ محتوى `SKILL.md` كتعليمات للموديل اللي بتستعملو.

</div>

---

Made by [@ahmadabushaar](https://github.com/ahmadabushaar). More skills: see my profile.
