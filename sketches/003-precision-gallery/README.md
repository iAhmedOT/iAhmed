# Precision Gallery

A disposable homepage direction for Ahmed AlOtaibi’s recruiter-facing portfolio.

## Direction

**Precision Gallery** treats the portfolio as a restrained editorial evidence index rather than a dashboard. The palette is black and ivory, the layout is portrait-led, and the hierarchy keeps recruiter needs first: role positioning, direct email access, and the strongest QA proof all appear immediately.

Key decisions:

- Location Framework QA is proof `01`, ahead of general support experience.
- Large serif display type is paired with system sans-serif text; no remote fonts are requested.
- Evidence is limited to three strong numbered entries, with concise and detailed reading modes.
- The dark proof rail uses restrained CSS perspective that flattens on hover; it is removed for reduced-motion users and narrow layouts.
- The page uses local portrait assets from `../../assets/` and has no framework, build step, CDN, analytics, or remote dependency.

## Interaction and accessibility

The native **Show detailed evidence** button toggles supplementary evidence bullets. It exposes state through `aria-pressed`, updates a polite status region, works with keyboard activation by default, and retains a visible focus ring. The document includes a skip link, one `h1`, semantic sections, native links/buttons, intrinsic portrait dimensions, and 44px minimum interactive targets.

## Files

- `index.html` — self-contained HTML with inline CSS and JavaScript
- `README.md` — direction and implementation notes

## Review locally

From the repository root:

```sh
python3 -m http.server 4173
```

Then open:

```text
http://127.0.0.1:4173/sketches/003-precision-gallery/
```

Target review widths: `1440px` desktop and `390px` mobile. This mockup must not be deployed or substituted for the production homepage without approval.
