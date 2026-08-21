---
name: writing
description: "Write posts, threads, captions, newsletters, and launch copy. Searchable local database with 12 platforms, 20 copy formulas, 12 tones, and 16 formats. Actions: write post, draft tweet, LinkedIn post, Instagram caption, thread, newsletter, blog intro, product launch copy, CTA. Platforms: X/Twitter, LinkedIn, Instagram, Facebook, Threads, TikTok, YouTube, Reddit, blog, newsletter, email. Uses brand voice when docs/brand-guidelines.md exists."
argument-hint: "[platform] [topic] [tone]"
license: MIT
metadata:
  author: claudekit
  version: "1.0.0"
---

# Writing - Post & Copy Intelligence

Searchable database of platform rules, copy formulas, tones, and post formats. Use this skill when the task is **writing words people will read**, not designing the visual around those words.

## When to Activate

- Social posts, threads, captions, or bios
- Launch / changelog / waitlist copy
- Newsletter issues or blog openings
- CTAs, hooks, subject lines, YouTube titles
- Rewrites: shorter, clearer, more on-brand, or more platform-native

Skip it for UI layout, banners, slide decks, or logo work — route those to `banner-design`, `slides`, or `design`. Pair this skill with those when the user wants **copy + visual**.

## Prerequisites

**Python:** Standard library only. On Windows, use `python` instead of `python3`.

```bash
python3 --version || python --version
```

## Search

The search script lives inside this skill directory. Always invoke it by its full path:

```bash
python3 .claude/skills/writing/scripts/search.py "<query>" --domain <domain>
python3 .claude/skills/writing/scripts/search.py "<query>" --brief
python3 .claude/skills/writing/scripts/search.py "<query>" --brief --platform linkedin --tone professional
```

| Domain | What you get |
|--------|----------------|
| `platform` | Character limits, hook rules, CTA/hashtag rules, Do/Don't |
| `formula` | AIDA, PAS, FAB, hook-story-offer, and 16 more templates |
| `tone` | Voice traits, sentence style, opener examples |
| `format` | Thread, single post, carousel caption, launch note, etc. |

`--brief` searches all four domains and returns a writing brief (platform constraints + formula + tone + format + template). **Always start with `--brief` for a new post.**

## Workflow

### Step 1: Extract the brief

From the user request, capture:

- **Platform** — X, LinkedIn, Instagram, blog, newsletter, email, … (ask if missing)
- **Goal** — announce, educate, persuade, hire, launch, comment on news
- **Audience** — who must care, and why now
- **Key fact** — one specific claim, number, or story (not a slogan)
- **CTA** — reply, click, waitlist, none
- **Language** — write in the user's language unless they specify otherwise
- **Brand** — if `docs/brand-guidelines.md` exists, inject voice via the `brand` skill

### Step 2: Generate a writing brief (REQUIRED)

```bash
python3 .claude/skills/writing/scripts/search.py "<platform> <goal> <audience> <keywords>" --brief
```

**Example:**

```bash
python3 .claude/skills/writing/scripts/search.py "linkedin saas launch professional founder" --brief
python3 .claude/skills/writing/scripts/search.py "x thread product hunt witty" --brief --platform x
```

### Step 3: Draft 2–3 options

For each option:

1. Obey the platform `char_limit`, `hook_rule`, and `cta_rule` from the brief
2. Follow the recommended formula template, then adapt — do not paste the skeleton
3. Match tone: sentence length, pronouns, emoji density
4. Put the strongest line first (hooks are not titles; they are the first readable line)
5. One idea per post; threads get one idea per post in the thread
6. Specifics beat adjectives ("shipped in 11 days" > "blazing fast")

Label options by angle, e.g. **Proof-led**, **Story-led**, **Contrarian**.

### Step 4: Present and revise

Show the drafts in the user's language. After each draft, add a one-line note: hook type, length, and CTA. Revise from feedback; do not regenerate from scratch unless asked.

If the user also wants a visual, hand off to `banner-design` or `design` (social photos) with the chosen headline + CTA.

## Hard Rules

- Never start with "In today's fast-paced world", "I'm excited to share", or "I am humbled"
- Never invent metrics, quotes, or customer names
- Never exceed the platform character limit
- Never dump 5 hashtags into an X post or a LinkedIn opener
- If a fact is missing, ask — do not fabricate a case study
- Match the user's language (Korean request → Korean draft)

## Pairing

| Also needed | Hand off to |
|-------------|-------------|
| Brand voice / messaging | `brand` |
| Social image / photo | `design` (social photos) |
| Cover, ad, or hero banner | `banner-design` |
| Pitch deck copy | `slides` (slide formulas, not this skill) |

## References

| Topic | File |
|-------|------|
| Creation workflow | `references/create.md` |
| Platform rules | `references/platforms.md` |
| Formula cheat sheet | `references/formulas.md` |
