# What should we measure a second time?

You kept eighteen signed readings and one energy from a dobro passage. They let you try a held pitch, a rising slide or a falling slide at several starting times and durations. Then someone asks about a bend that was missing from your list.

**You can work out which part of the recording to ask for.** Predict the sound of the proposed bend from what you kept. Remove the part you already measured. What remains gives the weights for one new reading.

[Try the calculation](../reread.py) · [The original report](03o-ringing.md) · [The disputed bend](03p-bend.md)

## Two sounds with the same report

Take the smooth 180 ms bend from [the previous study](03p-bend.md). It begins 3.75 Hz flat, rises just above the nominal pitch, dips again and finishes 4.25 Hz sharp. As before we fit both strings' strengths and phases and allow an error of 0.11 RMS.

The two synthetic sounds below agree on all nineteen saved numbers. Here is what we can say about the best error for that particular bend.

| Evidence | First sound | Second sound |
|---|---:|---:|
| From the report alone | 0.10934 to 0.11013 | 0.10934 to 0.11013 |
| One new signed reading | +0.003 | −0.003 |
| With that reading | 0.10934 to 0.10939 | 0.11008 to 0.11013 |
| Direct fit to the waveform | 0.109384 | 0.110122 |

The new reading settles the question in both cases. The first sound admits the bend. The second rules it out. The two sounds still admit a 150 ms note. Other 180 ms paths would need their own checks.

The new reading is a weighted sum across the four stored windows. It costs access to those samples. [One well placed sample of the old string](../listen.html#bend) answers a different question about all the allowed bends of one particular passage.

## How much did the first report leave out?

Use the mean product as the inner product and RMS as the norm. As [before](03o-ringing.md), let $P$ remove the two columns of the old ring from the waveform $y$. Write $W$ for the span of the projected upper columns in the original list and $Q$ for orthogonal projection onto $W$. We know the energy $E=\|Py\|^2$ and the inner products of $Py$ with a basis of $W$.

Solve the basis Gram system to recover $s=QPy$. The part we never measured has a known length,

$$
Py=s+v,\qquad v\perp W,\qquad \|v\|=\rho=\sqrt{E-\|s\|^2}.
$$

The value of $\rho$ is itself useful. If it is zero, we can try **any** new pitch curve and gate against $s$ as long as the old ring is still free to fit.

That happens in the [duration puzzle](03p-bend.md). We made its observation by adding two notes from the original list to an old ring. So $Py$ lies in $W$ exactly. The eighteen readings and the energy suffice even for the 4.060 to 4.061 Hz comparison. The checker uses the original samples for convenience. If we later add another window we also need to know what we projected out.

## A nineteenth signed reading

Specify a pitch trajectory, start and end together. Project its two columns off the old string. Call the orthogonal projection onto their span $A$. Fitting those columns to the known sound gives $As$. The part of this fit outside the first set of measurements is

$$
t=(I-Q)As.
$$

This is the part that could be supported or contradicted by something we missed. The true minimum squared error for this trajectory is

$$
\begin{aligned}
R^2 &= \|(I-A)(s+v)\|^2 \\
    &= \|(I-A)s\|^2-2\langle t,v\rangle+\|(I-A)v\|^2.
\end{aligned}
$$

The cross term follows from $\langle s,v\rangle=0$ and the symmetry of $A$. The last term is between zero and $\rho^2$. From the first report alone we can bound $|\langle t,v\rangle|$ by $\rho\|t\|$.

If $t$ is nonzero, ask for $c=\langle t/\|t\|,y\rangle$. The weights are perpendicular to both the old string and $W$, so the cross term is now known exactly. With $d=\|(I-A)s\|^2-2\|t\|c$ we have

$$
\max(0,d)\le R^2\le d+\rho^2.
$$

If $t=0$ we already have this bound with $d=\|(I-A)s\|^2$. **One extra reading reduces the uncertainty in squared error to at most the missing energy.** Before that, the cross term alone could span $4\rho\|t\|$.

Why choose this direction? Suppose a proposed reading sees only direction $w$ in the missing space. Remove that direction from $t$, leaving $t_\perp$. If it is nonzero, take $v=\pm\rho t_\perp/\|t_\perp\|$. The two completions agree on the proposed reading, their final quadratic terms agree, and their squared errors differ by $4\rho\|t_\perp\|$. Only a reading along $t$ always removes that first-order uncertainty when $\rho>0$ and $t\ne0$.

If the interval still crosses the budget, one more reading can finish this particular fit. The two candidate columns have at most two independent components outside $W$. The first direction $t$ lies in their span. Complete a basis there to recover both correlations. When $t=0$ and we took no reading, we may still need both.

### Make the two sounds

Let $y_0$ be the original passage, so $s=Py_0$. For the smooth bend we get $\|(I-A)s\|\simeq 0.109713$ and $\|t\|\simeq 0.0135043$. Use

$$
y_\pm=y_0\pm0.003\,t/\|t\|.
$$

All eighteen correlations stay fixed. Both energies increase by $0.003^2$. The new reading changes sign. The same 150 ms held fit that missed by less than 0.104212 on the original still fits by the triangle inequality.

Run `python3 reread.py` to reproduce the table. The [tests](../tests/test_reread.py) also check the inequalities on other completions. The identities use exact inner products. The examples use floating point. Very close to zero, subtracting two nearly equal energies can lose much of the precision in $\rho$.

## Which slides can share a reading?

Keep the report from the second sound. Try the same smooth frequency offsets with each of the four gates and with the upper string tuned zero, one or two cents above the low partial before bending. The bend stays on the same clock when we change a gate. This gives twelve proposals. The report already settles ten of them. The two in doubt both start at 30 ms and end at 210 ms.

One way to choose the next reading is to give all twelve proposals equal weight. Each has its own missing component $t_j$. A unit direction $w$ perpendicular to the original columns removes $\langle w,t_j\rangle^2$ from $\|t_j\|^2$. To reduce the sum of squared widths of the possible linear terms as much as we can before seeing the reply, maximise

$$
\sum_j\langle w,t_j\rangle^2.
$$

This is a principal component calculation. Take a leading unit eigenvector $b$ of the small Gram matrix $(\langle t_j,t_k\rangle)_{jk}$. Normalise $\sum_j b_j t_j$ to unit RMS. In fact the map $w\mapsto(\langle w,t_j\rangle)_j$ times its adjoint is that Gram matrix, so its largest eigenvalue gives the maximum.

This shared direction takes out **72.02%** of the sum of squares. Once we have the reply $c$, replace $\langle t_j,v\rangle$ in the error calculation by a number in the interval centred at $c\langle t_j,w\rangle$ with radius

$$
\sqrt{\rho^2-c^2}\ \sqrt{\|t_j\|^2-\langle t_j,w\rangle^2}.
$$

These are the two lengths left after removing $w$. Keep the previous allowance of zero to $\rho^2$ for the quadratic term. Here are the resulting error bounds on the second sound, rounded outwards.

| Upper tuning | One reading shared across twelve | One reading aimed at the one-cent bend |
|---|---:|---:|
| One cent | 0.10952 to 0.11013 | 0.11008 to 0.11013 |
| Two cents | 0.10937 to 0.10985 | 0.10977 to 0.10982 |

The wide interval in the top left reflects a real ambiguity. Replace the missing part $v$ of the second sound by $2cw-v$. This reflection keeps its length, the original report and the new reading. The one-cent bend now fits with error **0.109571**, where the second sound gave **0.110122**.

The focused reading does especially well here because we constructed the pair along its direction. On these sounds it recovers the whole missing vector. With tuning uncertain, the two-cent bend still fits. It would be a mistake to reject the duration on the strength of the one-cent result. Decide which distinction matters before choosing what to measure.

## Can we choose all the readings in advance?

There is a sharp price for asking to preserve **every** fit on **every** sound, even with exact real numbers. Count fixed linear readings in addition to the energy after removing the old string. Keep the four windows with 2,880 samples and the nominal one-cent separation.

| Pitch paths we may ask about later | Minimum fixed linear readings |
|---|---:|
| The twelve original gestures | 18 |
| Every bend in any positive frequency allowance around them | 2,878 |

The second line allows arbitrarily fast changes in frequency. We require the minimum error for each fully specified trajectory after fitting strengths and phases. A verdict about duration alone, a tolerance on the errors or a family of curves with just a few control points could have a much cheaper answer.

<details>
<summary>Why a tiny allowance can cost the whole projected waveform</summary>

Work in $H$, the orthogonal complement of the two old columns. Its dimension is 2,878. A basis of $H$ suffices. The [rank calculation and lower bound](03o-ringing.md#could-seventeen-do-it) settle the first line.

Suppose fewer than 2,878 fixed linear readings suffice for all the bends. Choose a unit vector $v\in H$ missed by all of them. For any $u\in H$ perpendicular to $v$, the two sounds $u+v$ and $u-v$ also have equal energy. If they give the same minimum error for a candidate plane with projection $A$, then

$$
0=\|A(u+v)\|^2-\|A(u-v)\|^2=4\langle u,Av\rangle .
$$

This must hold for every such $u$. Thus $Av$ is parallel to $v$. A projection then has just two possibilities, $Av=v$ or $Av=0$.

Now use only the 180 ms note with nominally held pitch. Its gate is positive at every retained sample except the first. We can perturb the phase independently by very small amounts at all those active samples. For example, put a smooth bump in **phase** around each sample, narrower than a sample interval. Scale its height so the derivative is within the frequency allowance. The bumps have disjoint supports. A box of such perturbations around zero exists for every positive allowance.

The two projected columns are independent at zero by the rank check. In a small enough box they stay independent and the projection varies continuously. On that connected box $Av$ cannot switch between $v$ and zero.

* **Always perpendicular?** Moving the phase at just one active sample $i$ changes at least one projected column by a nonzero multiple of $P e_i$, where $e_i$ is the corresponding coordinate vector. All these directions together span $H$. Indeed, a vector of $H$ perpendicular to all of them could have an entry only at the first sample. The old ring has a nonzero row there. Such a vector must vanish.
* **Always in the plane?** Choose an active $i$ for which $P e_i$ lies outside the original plane. Write $v$ in the two original columns. As we vary only phase $i$, the columns change only along $P e_i$. Independence of those three directions forces the two coefficients representing $v$ to stay fixed. Their combination of the cosine and sine at $i$ would have to stay constant through a whole interval of angles. Since the gate is positive, both coefficients must be zero.

Both possibilities contradict $\|v\|=1$. The energy cannot replace a missing linear reading in this worst case.

</details>

## A test for Ugly Duckling

Take a problem suggested by the Indian classical studies. A melody slides through a pitch as a rhythm stroke sounds on a low string. When does the melody settle? Did the player pick the melody string again? A single attack time for the mixture cannot answer both questions.

Keep candidate slides tied to their starts, stops and string assignments. Include a fresh pick on the moving string, a hammer-on and a stroke on the ringing neighbour as rivals to a continuous slide. If a small report leaves several possible, ask which omitted component of each proposed fit matters most. Two candidates with similar missing directions can share a reading. After measuring along one direction, the same argument applies to the enlarged measured space.

On generated performances, compare that choice with the same number of fixed readings and with a direct waveform fit. Exchange the strings' tunings and keep the gestures fixed. Score complete slides, invented attacks, missed attacks, incorrect durations and unresolved cases separately. Run once with the starting times supplied and once with detected starts to see where information was lost. A live version needs a buffer long enough to take the new reading. Record the delay before a decision as well as the number of readings.

[How much of the slide must we keep?](03r-buffer.md) compares the second pass with making the choice while samples are arriving. [Was that another pick?](03s-transfer.md) tests the prediction rule when both the instrument and the attack time are uncertain.

*Research note developed with OpenAI Codex. Both the sound pair and the checks are synthetic.*

[Notebook](../NOTEBOOK.md) · [How far can a pitch bend hide the end of a note?](03p-bend.md) · [Index](../README.md)
