# iAhmedOT.com Design and Performance Audit

## Executive read

The current site is credible, accessible, and content-complete, but visually it behaves like a long sequence of similar glass cards. The redesign opportunity is not to add spectacle; it is to create stronger hierarchy, make the featured QA story unmistakable, and use one dimensional metaphor to communicate Ahmed's troubleshooting process.

## What already works

- Recruiter positioning is explicit in the hero and repeated consistently through the page.
- Email is the primary call to action.
- The strongest Apple QA experience is visibly labeled and supported with concrete testing verbs.
- Semantic HTML exposes the complete portfolio without JavaScript.
- Native controls and clear section headings support keyboard and agent access.
- Light and dark modes already exist.
- The agent-readiness pass adds JSON-LD, canonical/social metadata, crawler guidance, sitemap, privacy disclosure, and a recoverable 404.

## Current visual constraints

- Hero, about, experience, projects, and contact rely on closely related rounded translucent cards, so section importance flattens as the page continues.
- The strongest proof—the Location Framework QA role—appears deep in the timeline instead of acting as a primary narrative anchor.
- The portrait has dimensional framing, but the depth is decorative rather than connected to the troubleshooting/validation story.
- The page is text-heavy at desktop and becomes a long uninterrupted stack on mobile.
- Repeated pills and card borders add interface chrome without always helping recruiters compare evidence.
- Below-fold content previously defaulted to hidden until IntersectionObserver fired, producing blank full-page captures; the baseline fix now keeps substantive content visible.
- Animated proof-point counters could be captured mid-flight with incorrect values; the baseline fix now renders final evidence statically at first paint.
- The current blue-gray visual system is professional but generic enough that it does not create a memorable point of view.

## Baseline measurements

Measured locally through Vercel's runtime and Lighthouse before optimization:

- Performance: 72
- Accessibility: 94
- Best Practices: 96
- SEO: 100
- LCP: 7.2 s
- Initial transfer: about 1.1 MiB
- Primary causes: oversized portrait, remote font request, missing intrinsic image dimensions, invalid tablist semantics, and missing favicon

After the baseline performance/accessibility fixes:

- Performance: 100
- Accessibility: 100
- Best Practices: 100
- SEO: 100
- FCP: 1.1 s
- LCP: 1.5 s
- Total blocking time: 0 ms
- CLS: 0
- Initial transfer: 87 KiB

These scores are local test results, not a promise about every device or network. They establish the budget the redesign must protect.

## Content hierarchy recommendation

1. Keep Ahmed's role positioning and email CTA above the fold.
2. Promote the featured QA role into a dedicated proof module rather than leaving it as one timeline row.
3. Compress older/supporting experience into a scannable secondary layer.
4. Organize projects by the capability they prove: release readiness, API troubleshooting, AI-output evaluation, and agent operations.
5. Express the method once: gather signals → reproduce behavior → document evidence → recommend the next step.
6. End with a short, confident contact section rather than another large card.

## 3D suitability assessment

### Strong use

A compact interactive system of layered evidence planes, a diagnostic prism, or a signal-to-resolution model can reinforce Ahmed's method. Interaction could reveal the four stages without hiding text.

### Weak use

- A 3D portrait
- A generic floating orb
- Rotating Apple-like hardware
- A large particle field
- An elaborate model attached to every project card

Those options add weight or ambiguity without improving a recruiter's understanding.

### Img2ThreeJS decision

No existing portfolio image is a suitable object reference whose reconstruction would strengthen the story. The portrait should remain photography, not become a procedural character. Therefore Img2ThreeJS is intentionally not used in the first mockup round. If Ahmed approves a direction centered on a specific physical artifact or provides a meaningful object reference, suitability can be reassessed through the full Img2ThreeJS intake and quality gates.

## Direction criteria

Every mockup must:

- Be materially different in layout and information hierarchy
- Show the primary email action immediately
- Feature QA evidence above generic skills
- Include one meaningful state transition
- Use system fonts and local assets only
- Work without a build step
- Include a static reduced-motion state
- Avoid deployment configuration changes
