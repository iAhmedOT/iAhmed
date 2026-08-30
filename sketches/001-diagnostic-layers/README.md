# Diagnostic Layers

A disposable, self-contained HTML mockup for Ahmed AlOtaibi’s recruiter portfolio.

## Direction

- Warm off-white editorial system with an asymmetric typographic hero
- Portrait integrated directly into the composition rather than placed in a glass card
- Restrained CSS 3D evidence stack that explains the four-stage diagnostic method
- High-contrast featured proof module for Location Framework QA
- Immediate `mailto:` action plus compact project and contact evidence

## Interaction

The four native buttons under **Diagnostic method** select and rotate the evidence planes. Buttons expose state through `aria-pressed`; Up/Down arrows move between stages, and standard Tab/Enter/Space behavior remains available. Reduced-motion preferences preserve the layer selection while removing the animated rotation.

## Run locally

From the repository root:

```sh
python3 -m http.server 4173
```

Then open:

```text
http://127.0.0.1:4173/sketches/001-diagnostic-layers/
```

## Implementation notes

- All CSS and JavaScript are inline in `index.html`.
- No framework, remote font, CDN, WebGL, or canvas is used.
- The only external file requests are existing local portrait assets in `../../assets/`.
- Semantic content remains readable with JavaScript disabled; JavaScript only changes the selected visual layer.
- Target viewports: 1440px desktop and 390px mobile, with no intended horizontal overflow.
- This mockup does not alter production files and is not intended for deployment without direction approval.
