# Which measurements still let two answers agree?

[Results guide](RESULTS.md) · [Eight-reading study](studies/03n-eight.md) · [Checker](probe_audit.py) · [Input generator](build_probe_example.py)

Imagine you have a stored waveform. You can inspect two samples, then choose six more. How often does that choice matter? Here is a small check you can run before building a reader. It needs Python 3.10 or newer and the standard library.

~~~sh
python3 build_probe_example.py > press-table.json
python3 probe_audit.py press-table.json
~~~

To use an existing table elsewhere, take just `probe_audit.py`, the table and the [code licence](LICENSE). The generator uses the rest of this repository to check and convert the performances. The checker reads no waveforms, answer estimates or trained weights.

## A worked comparison

Start with the [94 sudden presses and 94 rises](studies/03k-minimum.md) chosen to challenge fixed schedules. Every one fits the same earlier observations. Each rise lasts 16.001 ms. Cross **every step with every rise**, including performances that originally came from different pairs. We care about the worst case because an identical report forces at least 8.0005 ms of error on one member.

| What the listener sees | Comparisons still able to give identical answers, out of 8,836 |
|---|---:|
| Opening pair alone | 648 |
| Opening pair plus six fixed readings from plan 21 | 166 |
| Same budget, choosing the six from the opening replies | **0** |
| Same menus and cuts, assigning the plans in reverse order | 309 |

Plan 21 is best **among these 23 fixed lists**. The [separate lower bound](studies/03k-minimum.md) rules out a perfect fixed solution with fewer than 26 readings anywhere in the note. The count of 166 has no such optimality claim.

Of the 648, **374** can reach more than one plan with shared opening replies. Checking just a midpoint or the noiseless path would skip some choices. Reversing the plan order keeps the same frames available at the same price. The difference shows why the link from replies to frames matters.

Raise the error per reading from seven to eight counts. Five comparisons now defeat the conditional rule, beginning with step 10 and rise 10 on plan 8. This gives a failure case for implementations that always return a definite answer.

These are deliberately difficult examples. The counts are not error rates on music, and the 8,836 comparisons share performances. A zero rules out shared replies between the two labels **in this table**. To cover all intermediate durations and continuously varying starting conditions, see [the separate numerical bounds](studies/03n-eight.md#why-eight-work-for-every-fit).

## How to read a table

Here is a complete input. The first reading can lead to either plan. The third column just fails to separate the two cases.

~~~json
{
  "columns": ["pilot", "left", "right"],
  "errors": [1, 1, 1],
  "pilot": ["pilot"],
  "weights": [1],
  "cuts": [0],
  "plans": [["left"], ["right"]],
  "cases": [
    ["a", "step", [0, 0, 0]],
    ["b", "rise", [0, 3, 2]]
  ]
}
~~~

* A case has a unique name, a string giving the answer of interest, and integer predictions in column order. Encode each complete performance once. Keep its tuning, timing and excitation consistent across the columns. Rows must already satisfy any evidence supplied before this exercise.
* Each column has its own nonnegative error radius. A reply may take any **real** value in the closed interval around its prediction. The allowed set is a product of these intervals. A shared RMS allowance, overlapping windows with constrained errors or uncertain time alignment may require a different model.
* Multiply the pilot replies by the corresponding weights and sum. Use plan 1 below the first cut, then advance one plan at each cut, including equality. The pilot columns are always read. Each plan lists the same number of distinct further columns. The cost counts columns. Separately charge any capture time, window width or latency relevant to the application.
* All stored numbers are integers. The example uses millionths of a count. Its weights are −11 and 10, so its cuts are ten times the published contrasts in the same units. We allow one extra millionth per column for the conversion of bounded waveform predictions. [The tests](tests/test_probe_audit.py) also shrink each seven-count radius by one millionth. Both enclosures give the same counts. The same check works at eight counts.

## Why the calculation works

For two cases with predictions $x_i,z_i$ and error radius $e_i$, the possible common replies are

$$
I_i=[\max(x_i,z_i)-e_i,\ \min(x_i,z_i)+e_i].
$$

If any pilot interval is empty, the opening already separates the cases. Otherwise take the smallest and largest weighted sum on the common pilot intervals. A negative weight exchanges the two endpoints. Every value between the extremes is attainable. This gives the full range of plans for which **the very same opening replies** can send both cases to that plan.

For each such plan we need at least one extra gap strictly greater than $2e_i$. Equality still allows the shared midpoint. If a plan lacks such a gap, each of its further columns has a common reply. Together with the opening replies this gives one indistinguishable report. The checker counts the pair once even if several plans fail. It also tests every plan as a fixed choice, ignoring the cuts.

`fixed_misses` gives the counts in plan order. `conditional_misses` counts failures of the rule using the cuts. `first_conditional_miss` gives two case names and one reachable plan when a collision exists. Plan numbers start at one. A collision is evidence against a guaranteed decision from those readings. Some reports from the two cases may still be distinguishable.

## Bring another problem

1. Pick a decision such as whether an already sounding string changed state. Keep the true cause separate if an echo or a new pick can give the same state.
2. Freeze the observations and tolerances, the available times and the choices before checking fresh performances. Include examples where different histories yield the same sound. The checker should preserve these ties.
3. Compare equal costs. Repeat the run with wider error bounds, a shifted clock and a change in the relation assumed to persist between passages. Check if apparent gains rely on exact alignment.
4. For an observed report, keep every compatible history. Report a single answer only when they all agree. Keep disagreement separate from a report that fits no history.

*The checker, synthetic example and tests were developed with OpenAI Codex. The example uses the stored note from this project. No real performance was used.*
