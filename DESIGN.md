# Design notes

The site's look was redone on 2026-12-12 with Anthropic's
[frontend-design skill](https://github.com/anthropics/claude-plugins-official/tree/c976f697a0dd0ea98e9836908c6954f490674239/plugins/frontend-design)
(Apache 2.0). The original look is kept as `styles-before.css`, and a switch under the diagram flips between them.
The switch calls it the design hammer: one redesign of one page fails the Hammer Test, so a skill used once was the right tool, not a factory.
The mobile diagram (a tall layout under 640px) is a fix, not part of the design pass, so it shows in both.

## Brief

- **Subject:** engineering drawings for AI factories: the parts a pipeline of agents needs, drawn like a machine.
- **Audience:** people who use coding agents every day and keep doing the same work by hand.
- **Primary job:** understand the 13 parts by playing with the machine, then open a pattern or install the skill.

## Plan

**Colour** (cyanotype print, with safety yellow as the one accent)

| Name | Hex | Use |
|---|---|---|
| Cyanotype | `#1a4778` | page |
| Deep print | `#0f2f57` | panels, the machine |
| Line | `#f3f7fb` | text, drawn lines |
| Faded line | `#b3c7dd` | secondary text |
| Safety yellow | `#ffc61a` | part numbers, selection, the main button |
| Signal red / Run green | `#ff6a55` / `#7be3a7` | the diagram's state only |

**Type**

- Display: Big Shoulders Display, heavy. Factory signage, condensed, so long part names fit the diagram's boxes.
- Body: Public Sans. Plain, specification-document sans.
- Mono (JetBrains Mono) only for code, file names and the 00–12 part numbers, which are real identifiers.

**Layout**

```
+-----------------------------------------------+----------------------+
| FACTORY                                       | Title  Factory Factory|
| FACTORY      (display, very large)            | Dwg    FF-12  Rev D   |
| lede                                          | Scale  none  Sheet 1/1|
| nav                                           | Medium markdown       |
+-----------------------------------------------+----------------------+
(1) The story      left-aligned sections, a circled sheet callout per section
(2) The blueprint  the machine is the hero of the page
...
```

**Principles**

1. The one bold thing is the drawing itself: the title block in the masthead and the machine. Everything else is quiet.
2. Structure only where a real drawing has it: the title block, numbered parts (they are a sequence), section callouts.
3. Sentence case everywhere; no tracked all-caps labels.

## Review against the brief (before building)

- The old masthead put a middle-dot meta string ("Drawing no. FF-12 · Sheet 1 of 1 · Rev. C") above the title: a
  template tell. **Changed:** it becomes a real title block, the box in the corner of every engineering drawing.
- Every label and button was tracked all-caps monospace. **Changed:** sentence case in Public Sans; mono kept only
  where the text is an identifier.
- The outlined monospace title read as generic "techy". **Changed:** solid Big Shoulders, which comes from factory
  signage and fits the subject.
- The yellow "§2" tag boxes read as eyebrows. **Changed:** a circled sheet callout, as drawing sets number their sheets.
- Kept: blueprint blue and the grid. That is the subject, not a default.

## Tried

- 2026-12-12: first pass as above.
