# Elevated Current

A disposable approval mockup that refines the current iAhmedOT portfolio without replacing its identity.

## Direction

This direction preserves the recognizable blue-gray palette, day/night themes, rounded portrait-led hero, calm technical voice, and recruiter-first content. It changes the hierarchy rather than the brand:

- The verified `1200+`, `98/100`, and `150+` proof values are integrated into the hero as supporting evidence, not presented as a generic dashboard.
- Location Framework QA is the first major section after the hero.
- Supporting experience and projects use ruled evidence rows instead of repeating same-weight glass cards.
- KXSF Radio V2, AI Output Review Tool, and agent-based engineering workflows preserve the production site’s evidence-bound attribution.
- One restrained CSS/SVG diagnostic plane communicates **Gather → Reproduce → Verify → Report**. Its single moving pulse is the authored motion moment; reduced-motion mode removes the pulse and portrait perspective.

## Theme behavior

The native **Theme preview** select supports:

- **Auto** — day from 07:00 through 18:59 local time, night otherwise
- **Day** — manual day preview
- **Night** — manual night preview

Direct query overrides set the initial preview:

- `?theme=day`
- `?theme=night`

With JavaScript unavailable, the semantic page content remains readable and the day theme is the static fallback.

## Accessibility and performance

- One `h1`
- Semantic sections, headings, definition list, evidence lists, links, and native select control
- Skip link and visible `:focus-visible` treatment
- Interactive targets are at least 44px high
- Local portrait assets only; no remote font, CDN, analytics, framework, or network dependency
- Responsive rules target zero horizontal overflow at 390px
- Self-contained HTML with inline CSS/JavaScript
- Source HTML is below the 150 KiB initial-transfer target; the existing JPEG is only a fallback behind local WebP sources and is excluded from that target

## Review locally

From the repository root:

```sh
python3 -m http.server 4173
```

Open:

```text
http://127.0.0.1:4173/sketches/004-current-elevated/
http://127.0.0.1:4173/sketches/004-current-elevated/?theme=day
http://127.0.0.1:4173/sketches/004-current-elevated/?theme=night
```

Review at `1440px` desktop and `390px` mobile. This mockup is disposable: do not substitute it for production, commit it, push it, or deploy it without explicit approval.
