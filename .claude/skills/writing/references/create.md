# Create a post

Use this workflow whenever the user asks to write, draft, rewrite, or caption something.

## 1. Collect what is missing

Ask only for fields that would change the draft. Do not interview for everything.

| Field | Ask if missing | Default |
|-------|----------------|---------|
| Platform | Yes — rules differ | X if they said "글" / "post" with no channel |
| Goal | Yes | Announce |
| Audience | Only if unclear | The product's current users |
| Key fact | Yes — never invent | — |
| CTA | Soft default | None |
| Language | Infer from the user | Same as the request |
| Count | Optional | 3 options |

## 2. Search

```bash
python3 .claude/skills/writing/scripts/search.py "<platform> <goal> <audience> <keywords>" --brief
```

Bias when the user was explicit:

```bash
python3 .claude/skills/writing/scripts/search.py "product hunt launch thread" --brief --platform x --tone witty
```

If `docs/brand-guidelines.md` exists, run the brand inject script and apply voice traits on top of the brief.

## 3. Draft

Write **2–3 options**, each labeled:

- **Proof-led** — number, customer, or ship date first
- **Story-led** — one scene, then the point
- **Contrarian** — named myth, then the receipt

For every option:

1. First line = hook (must work if the rest is clipped)
2. Stay inside `char_limit` / `best_length`
3. One CTA or none
4. Specifics only from the user or from files they pointed at
5. User's language

After each option, one meta line: `{format} · {N} chars · {CTA type}`.

## 4. Threads and carousels

- **Thread:** outline beats first (one line each), then expand. Number posts. Closer holds the CTA.
- **Carousel:** write slide titles before body copy. Slide 1 is a poster; last slide recaps + save/follow.

## 5. Revision passes

When the user says "더 짧게", "더 부드럽게", "영어로":

- Re-run `--brief` only if platform or goal changed
- Otherwise edit the chosen option in place
- Show a diff-style before/after only if they asked to compare

## 6. Visual handoff

If they also want an image, pass the chosen headline + CTA to `banner-design` or `design` (social photos). Do not invent a new headline during the visual step.
