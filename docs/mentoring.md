**English** | [Português](pt-BR/mentoring.md)

# Mentoring guide: Deforestation by municipality

Read the README first. Use the [simulator](https://sophie-pyxis.github.io/case-deforestation-monitoring/#simulator). Answer alone, and only then read what a good answer needs.

## Senior engineer

| Question | A good answer contains |
|---|---|
| An alert crosses a border. When do you measure its area? | After the cut. The sum of the pieces must equal the alert, and a test proves it. |
| Two satellites report one place with slightly different edges. What do you count? | The joined ground, once. It also says that the join is a little larger than the truth, because edges only grow. |
| A file has an alert with no date. What happens? | The run stops and names the alert. Leaving it out in silence is worse than stopping. |
| The areas look right, but the points are in the Atlantic. What happened? | Latitude and longitude were swapped. Area alone does not show it; a location check does. |
| How do you test an area calculation? | With a second ruler that does not share the code: the ellipsoid, or an official number. |

## Principal engineer

| Question | A good answer contains |
|---|---|
| The total differs from the truth by 0.7%. Is the system good? | Not yet known. It asks for missed and false ground apart, because errors with opposite signs cancel each other. |
| How do you choose the minimum alert size? | It shows both curves, asks what a missed cut and a useless visit cost, and does not tune the size until the total looks nice. |
| How would you run this for the whole country every day? | Grid cells, an index, reconciliation for each cell and for the sum, and a plan for polygons on cell edges. It measures before it buys a database. |
| A correction for August arrives in October. What changes? | Every month from August on, because the first month wins. It keeps the published version and explains the difference. |
| Would you use H3 here? | For grouping and maps, yes. For a legal area, no: it names the measured error at the edges. |

## Principal architect

| Question | A good answer contains |
|---|---|
| A mayor disputes the number. What must you have kept? | Input files with their version, rules, code version, amounts left out, and who approved the publication. |
| Who decides that an alert is a crime? | Not this system. It names the authority, the evidence that is needed, and the harm of a public false alarm. |
| The ranking uses the share of territory. Who wins and who loses? | Small places rise, large places with many hectares fall. It shows both columns and says which decision each one serves. |
| Two properties claim the same ground. Who solves it? | The land authority. The system reports the shared hectares and does not invent a border. |
| Is a correlation with GDP useful here? | It can raise a question. It proves no cause, and the area error may differ between regions. |

## An exercise for one hour

1. In the simulator, find a choice with a total less than 1% away from the truth.
2. Write one sentence that a newspaper would print about this total.
3. Now read missed and false hectares. Write the sentence again.

## The same idea in other repositories

Read the two decisions side by side. The idea is the same, and the reasons are not.

| Idea | Here | There |
|---|---|---|
| Refuse what cannot be understood | [0003](adr/0003-refuse-unknown-crs.md) | [GRARED: refuse the impossible, warn about the unlikely](https://github.com/sophie-pyxis/IAG_USP-GRARED-v2/blob/main/docs/adr/0004-refuse-or-warn.md) |
| Report the conflict in place of hiding it | [0006](adr/0006-report-shared-ground.md) | [Beverage lakehouse: keep returns and unknown channels](https://github.com/sophie-pyxis/case-beverage-sales-lakehouse/blob/main/docs/adr/0002-keep-returns-and-unknowns.md) |
| Count one thing once | [0005](adr/0005-first-month-wins.md) | [Credit score: a retry returns the first score](https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/docs/adr/0003-idempotent-writes.md) |

**Compare.** The first month wins here, and the first answer wins in the credit score. When would the last one be the right choice?

Which level would each decision have in your company, and who would approve it? The [decision guide](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/decision-guide.md) of ADR Hub helps you to answer.

The free course [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/#casos) lists the lessons that use this repository.
