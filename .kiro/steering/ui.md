---
inclusion: fileMatch
fileMatchPattern: ["app/templates/**", "app/static/**"]
---

# HuntFlow — UI/UX Conventions

## Colours

| Token | Hex | Use for |
| --- | --- | --- |
| `--color-primary` | `#DDE3E8` | Page background, cards, input backgrounds. |
| `--color-secondary` | `#3A0F34` | Body text, header and nav bar, primary buttons (white text), links. |
| `--color-accent` | `#EAAA00` | Highlights only: active nav item, "new match" badge, key call to action. |

- Define tokens once in `app/static/css/tokens.css`; templates and other CSS never use raw hex values.
- Accent appears only on secondary (plum) surfaces, or as a fill with plum text. Never gold text, icons or borders on the light background (1.6:1 contrast fails WCAG); never white text on gold (2.1:1).
- Focus ring: gold on plum surfaces, plum on light surfaces.
- Status colours are a separate token set, defined with the dashboard design; they never reuse the accent.

## Behaviour and wording

- Show statuses with their exact names (see `domain.md`) as a text label, never by colour alone.
- Validation errors appear next to the field in plain language that says how to fix it, e.g. "You already track Backend Developer at Acme."
- Ask for confirmation before deleting an application or the account, and say what will be lost.
- Portal links open in a new tab with `rel="noopener noreferrer"` and show the link's domain.
- Use HTMX for partial updates; every action still works as a normal form submit.
- Render untrusted text with Jinja2 autoescaping; never mark it `|safe`.

## Accessibility

Every input has a visible `<label>`; all actions work with the keyboard; text contrast is at least 4.5:1 and UI-component contrast at least 3:1; pages use semantic headings and landmarks.
