# Sankey

**Best for:** a quantity that moves, splits and merges — energy from source to end use, budget from revenue to margin, users from acquisition to churn, material from production to disposal. Use when the reader's question is "where does it all go, and how much survives the trip?"

Not for: a hierarchy with no flow (use a **tree**), part-of-whole at a single moment (use a **treemap**), a sequence of steps with no quantity attached (use a **flowchart**), or a conversion funnel where every stage is a strict subset of the one before and nothing branches (use **pyramid / funnel**, which says the same thing with less ink).

The grammar nothing else provides: **flow-conserving ribbons between staged nodes.** A ribbon's width is a volume, that volume survives from one stage to the next, and a node is a place where volumes merge and split.

## Layout conventions

- **Plot area:** `x` 40 → 956, `y` 40 → 420 inside a `0 0 1000 500` viewBox — the same rhythm as bar, line, scatter and treemap, so the legend block lands where a reader of those types already expects it (rule at `y=462`, `LEGEND` at `478`, keys at `488`).
- **Stages: 2 to 4.** Two is source → target. Past four, columns get too narrow to label and ribbons cross too often to trace; split the figure or aggregate a stage. The shipped example runs four.
- **Numbered stage headers** across the top, one per column, in mono 8px `muted` caps at `letter-spacing="0.18em"`, on the baseline `y=56` under a hairline rule at `y=40`. `01 / WHERE THEY CAME FROM`, `02 / DEVICE`. Number them: past two columns the reader needs the direction of travel, and a numbered header gives it once for the whole figure instead of an arrowhead in every corridor. Anchor each header to its column's `x` so header and node share an edge.
- **Nodes are thin vertical bars**, 8px wide, `rx="2"`, never boxes. A box has an area, and area encodes nothing here — only width does.
- **Node stacks:** the column with the most nodes fills the band and fixes the scale; every other column is centred on the same midline at that same scale. Uniform 16px gaps between bars in a column. A column with one node is legitimate — it is a pool everything passes through.
- **Node labels** sit on a shelf 16px right of the bar, top-aligned with it:
  - name — Geist 12px 600, `ink`, at the bar's top edge + 13
  - value — Geist Mono 9px, `muted`, + 26: `4,080 · 34%`
  - sublabel — Geist Mono 8px, `muted`, + 38, opening with an em dash: `— only 30% finish`
  The **sublabel is optional, and most nodes should not have one.** It earns its line only where the name cannot carry the meaning: what an aggregate contains, or a finding the number alone will not deliver (`— the largest drop-off`). A sublabel that restates its own node name is the name twice. A sublabel on every node is a paragraph laid over a diagram; the shipped example runs five on eleven.
  A three-line block is 38px tall, which is taller than a small node. That is fine — the block may run into the gap below its bar — but it must stop short of the *next* node's name, which is what sets the 16px gap.
- **Ribbons** are a closed path of two cubic edges with control points on the corridor midline: `M x0,y0t C xm,y0t xm,y1t x1,y1t L x1,y1b C xm,y1b xm,y0b x0,y0b Z`. Keep that shape — `scripts/verify-sankey.py` reads it to check conservation, and reports any path it cannot parse rather than skipping it.
- **Ribbon separation:** every ribbon takes a 0.75px **paper** hairline. Ribbons leaving a node sit flush against each other; without a separator, four streams converging on one node read as a single shape. The stroke is paper, never ink — an ink outline on a shape this large reads as a border and fights the fill.
- **Fill:** one `accent` class plus **at most two** `ink` steps. Three ink steps inside the contrast ceiling are indistinguishable in a 16×10 legend swatch, which makes the third one decoration. Let the classes encode the distinction the *title* asks about, not every distinction available: the shipped example spends them on what finished (`accent 0.16`), what was lost (`ink 0.13`) and what has not resolved yet (`ink 0.07`), so the whole left of the figure is neutral and the last corridor is where it resolves.
- **Paint properties live on the element or nowhere.** `fill`, `fill-opacity`, `opacity` and `stroke-width` go on the shape they paint, as attributes. Not on an `<svg>` or `<g>` ancestor, not in a stylesheet, and not through a `style` or a `class` on any of those — a ribbon, a node bar or a container. Every one of those routes reaches a ribbon without appearing on it, and each decides whether the ribbon renders at all and how wide: a ribbon with no fill of its own inherits `fill="none"` from its parent and vanishes while every coordinate stays correct. `scripts/verify-sankey.py` refuses a figure that does this rather than certifying it.
- **Write the value the browser will resolve to.** CSS clamps an alpha to `[0,1]`, so `rgb(235 108 54 / -0.5)` renders fully transparent — a ribbon that balances every sum and leaves a hole in the picture. The same goes for `fill-opacity` and `opacity`: any spelling of zero (`0`, `.0`, `+0`, `0e5`, `0%`, or anything negative) means the shape is not there, and the checker treats it as absent rather than as drawn.
- **A sankey file may only contain what the checker can read.** `scripts/verify-sankey.py` works from an allowlist — the elements, attributes and CSS properties a conforming figure uses — and refuses anything else rather than certifying it. In practice that means: no `<a>`, `<use>`, `<switch>`, `<marker>` or a second nested `<svg>`; no geometry parked in `<defs>`, which defines shapes rather than drawing them; no `systemLanguage`, `filter`, `vector-effect` or `pathLength`; no paint served from `url(#…)` on anything but the full-bleed paper; and no stylesheet rule reaching the figure that sets anything beyond size and box properties. Every one of those changes what renders while leaving the coordinates correct, which is precisely the failure this type cannot survive. If you need one, teach the checker what it does first.
- **Never encode volume with tone.** Width already carries it, and a second encoding of the same quantity is ink a reader will waste time decoding.
- **Node ordering** follows the data's own logic — best outcome to worst, largest to smallest, most-of-something to least — and then you accept the crossings you get. Crossings that come from the data are the point; crossings manufactured by reordering are decoration. If a reordering removes a genuine crossing without lying, take it: the shipped example orders the first three columns by size, which is the convention a reader expects and the ordering that keeps the fans legible. The outcome column breaks it deliberately: the focal node leads even though it is the smaller of the two, because it sits directly opposite the node that feeds it and putting the larger one first would drag that ribbon across the whole corridor for nothing.
- **Ribbon annotations** are optional and rare: one mono 8px `muted` label at `letter-spacing="0.14em"`, laid along a ribbon where its run is flattest — usually at one end, since horizontal text on a steep diagonal reads as a mistake. No paper mask: a mask wide enough to read would punch a hole in the flow.
- **A dashed 1px `ink` stroke** with no fill is available for a relationship that is *not* a volume — a selection, a dependency, an influence. Use it at most once per figure, name it in the legend, and never let it touch the conservation arithmetic. All three properties are enforced: `fill="none"`, a `stroke-dasharray` that actually dashes, and a stroke no wider than 2px. "Has a dasharray" is not the test — an invalid or all-zero pattern (`banana`, `0`, `0 0`, `none`, a negative, or an unrecognised unit like `4foo`) makes the browser drop the property and draw a solid line, which is not this form. A real unit is fine whatever it resolves against — `4em`, `4%`, `4cap`, `4dvh`, `4cqw` all dash — because the sign of the number settles positivity without the unit having to be resolved. A fat unfilled stroke renders as a band a reader reads as volume, so it is treated as a malformed ribbon rather than waved through. The shipped example has no such relationship and shows none.
- **Legend:** the house block (rule, `LEGEND`, keys at 224px pitch), naming every ribbon class. Keys carry no numbers — the nodes already print them, and a number in two places is a number that will drift. The source line rides the `LEGEND` row, right-aligned in mono 8px, stating what width encodes, the dataset, its date, the total, and any reconciliation applied to it. Write it as plain noun phrases separated by middots, the way every other type does — a source line is provenance, not commentary, and a clause with a verb in it (`ROUNDED TO 0.1, EVERY STAGE BALANCES`) reads as an excuse rather than a citation.
- **Contrast:** node labels sit on the ribbons, so compute against the tint you actually ship. The value line is `muted`, not `ink`: measured against the composited fill it holds 4.5:1 up to **0.14 on light paper and 0.12 on dark**. Two 0.14 ribbons stacked measure 3.74:1 and fail — so **a label must never sit where ribbons overlap**. Beside a node bar the ribbons leaving it are contiguous but not crossed, which is exactly why the label shelf belongs there and not mid-corridor. Never use `soft` for text; it measures 3.48:1 on paper.

### Node and ribbon element pattern

```svg
<!-- Ribbon: paper hairline separates it from its neighbours where they sit flush -->
<path d="M 520,80 C 636,80 636,88 752,88 L 752,184 C 636,184 636,176 520,176 Z" fill="rgba(235,108,54,0.16)" stroke="#f5f5f5" stroke-width="0.75"/>
<!-- Node bar + label block; the sublabel line is present only when it earns its place -->
<rect x="512" y="216" width="8" height="102" rx="2" fill="#2d3142"/>
<text x="528" y="229" fill="#2d3142" font-size="12" font-weight="600" font-family="'Geist', sans-serif">Stopped at payment</text>
<text x="528" y="242" fill="#4f5d75" font-size="9" font-family="'Geist Mono', monospace">4,080 · 34%</text>
<text x="528" y="254" fill="#4f5d75" font-size="8" font-family="'Geist Mono', monospace">— the largest drop-off</text>
```

Non-focal ribbon: `fill="rgba(45,49,66,0.13)"` or `0.07`. Focal node bar: `fill="#eb6c36"`.

## Honest-data rule

**Width is the only encoding, and it is conserved.**

- **What enters a node must leave it.** A ribbon quietly narrowed between two stages is invisible, because the eye has no reference width to compare against: 7,200 sessions arriving and 7,000 departing looks exactly like 7,200 arriving and 7,200 departing. Volume that genuinely leaves the story gets a **named node in the final column** — "lost", "rejected", "unaccounted" — never a quiet disappearance. A funnel is where this gets cheated most often: every session that abandons the form is still on the page. Every stage must show the same whole.
- **A ribbon never changes width along its run.** Its two ends are hundreds of pixels apart, so a taper of a few pixels reads as perspective. It is not.
- **Never scale a ribbon to make it visible.** A flow too thin to see is a true statement about the data, and a hairline ribbon is honest even when it is mute. But a ribbon nobody can see communicates nothing, so if its thinness is not itself the point, fold it into a named "other" — which keeps the arithmetic whole — rather than inflating it. If *several* are invisible at the target size, aggregate them, or the data wants a bar chart.
- **A node is a pool, not a junction.** A sankey never claims that a particular inflow became a particular outflow. Most sources do not cross-tabulate inputs against outputs, and a reader who traces a ribbon through a merge node must not come away with a join you cannot support. Say so where it matters.
- **Do not split a node finer than your data supports.** Merging is always safe; splitting invents the join. Aggregate freely, and put what the merge hides in the sublabel.
- **Say where the numbers came from, or say that they are made up.** Real sources round each figure independently and then do not add up, and a sankey cannot ship that, because its own gate requires every node to balance. Reconcile onto a stated grid, keep the movement smaller than the grid step, and name the reconciliation in the source line — never let a stage balance by silently absorbing the residue into the largest node. When the data is illustrative, choose numbers that conserve exactly and label them illustrative; inventing numbers is fine, dressing them in a provenance they do not have is not.
- **Define the unit in the frame.** A domain unit is jargon to everyone outside the domain, and the minimal variants carry no prose to lean on — a reader meeting a bare `4,080` eleven times has been given a number they cannot size. Name the unit in the source line (`RIBBON WIDTH = SESSIONS`), and where the unit is itself jargon, spell it out and give the shorthand in the same breath. Don't convert away from the source's own unit to dodge the problem; that trades a wording fix for an arithmetic risk.
- **Make printed parts reconcile too.** Rounding each share independently is how a column of parts sums to 99.9 under a total labelled 100%. Allocate the rounding residue by largest remainder, or say in the source line that the parts do not sum.

`scripts/verify-sankey.py` gates conservation at every node, stage totals against each other, ribbon-width constancy, and each node's drawn height against the value printed beside it. With `--all` it also checks that all three variants are present and geometrically identical — the mechanical form of "generate the variants, don't hand-copy them" — and that the element pattern above is a literal excerpt of the shipped example, so this page cannot quietly drift from the figure it documents.

## Anti-patterns

- Volume that vanishes between two stages, or stage totals that don't match.
- A ribbon that tapers, or one widened so it can be seen.
- More than four stages, or so many ribbons that no single one can be followed by eye.
- A second hue for a second flow class — one accent and the ink ramp covers it, and a rainbow of ribbons destroys the focal reading.
- More than two ink steps: the third is indistinguishable in a legend swatch.
- Tone used to encode volume, which width already encodes.
- A sublabel on every node. Most nodes do not need one, and eleven of them is a paragraph laid over a diagram.
- Reordering nodes to manufacture crossings, or curving ribbons harder than the geometry needs.
- Labels laid over overlapping ribbons, where the compounded tint drops the text under 4.5:1.
- Arrowheads on every ribbon: numbered stage headers carry the direction once, for the whole figure.
- Interactive filters or hover-only labels — output here is static and script-free (ADR 0001); every label must be readable in one frame.

## Examples

- `assets/example-sankey.html` — minimal light
- `assets/example-sankey-dark.html` — minimal dark
- `assets/example-sankey-full.html` — full editorial
