# How much of the slide must we keep?

A dobro player slides past a ringing D. The listener could save two numbers as the sound arrives, or wait until it knows the phase and ask for one especially useful number. Does it have to keep the recording to do that?

[Turn the phase](../listen.html#buffer) · [Run the listeners](../buffer.py) · [Check the bounds](../buffer_bounds.py)

## Three ways to listen

At 210 ms we want to decide whether a note that could have lasted 150 ms could also have lasted longer. Everyone gets the same [eighteen signed readings and one energy](03o-ringing.md). A new reading is a single weighted sum of waveform samples. Here are the extra costs for a particular family of passages.

| When do we choose the weights? | Extra readings | Audio to keep for later |
|---|---:|---:|
| Before the performance | 2 necessary and sufficient | None |
| After the report arrives at 210 ms | 1 | The last **1,430 samples**, necessary and sufficient |
| During the performance at 65 ms | 1 chosen from **16** | None |

There is a catch in the middle row. The best of all possible single readings can depend on the phase of the sound. By the time we have the report we need **59.58 ms** of audio to take it. With one fewer sample, even inspecting the whole remaining recording can fail.

The surprise is the third row. Two proposals differ only at the start of the note. Their difference has finished sounding by 65 ms. While the report is still coming in, four such differences already tell us the direction to listen in. Four bits select one of sixteen sets of weights. Its sum can start on the next sample.

All three answers arrive at 210 ms. This saves replay and storage. It does not move the decision 145 ms earlier. Two fixed running sums are a particularly simple baseline for a real listener. Counting sums alone leaves out the arithmetic, coefficient storage and cost of choosing among them.

## Hear the last 1,429 samples

Here is the whole difficulty in two synthetic recordings. They have the same first report, the same low string and exactly the same last 1,429 samples. Play the last 1,430 and there is one sample where they differ.

| Recording | Best 150 ms error at most | Best 180 ms error | Durations within 0.11 |
|---|---:|---:|---|
| First | 0.003 | 0.109899556 | 150 and 180 ms |
| Second | 0.003 | 0.110100251 | 150 ms |

Both lie just outside the narrow band of uncertainty we agreed to avoid. The listener is promised that the closest wrong-duration fit has RMS error at most **0.1099** or at least **0.1101**. With no such promise the listener returns an interval and can leave the answer open. In fact the stored listener needs the promise on these two examples.

## Exactly what is given?

Use [the two strings and four windows](03p-bend.md) at 24 kHz. The old D3 ring has known frequency and decay and free strength and phase. Its eighth partial overlaps the fourth of the moving D4. We hear samples 720 through 2159 and 3600 through 5039, corresponding to 30–90 and 150–210 ms. All inner products use the mean over these $N=2880$ samples, even on a shorter piece with zeros elsewhere. Length means RMS.

The 48 proposed upper notes combine the following choices.

* Start at 30 or 60 ms, end at 180 or 210 ms.
* Start from the nominal tuning zero, one or two cents above the low partial at the centre of the reference path.
* Use a held pitch, a slope of $-170$ or $+170$ Hz per second, or the [smooth 4.25 Hz bend](03p-bend.md#constructing-the-two-durations) added to a held pitch. The bend keeps its original clock across the different gates.

Each candidate gets a fresh fit of both coefficient pairs. We keep the original one-cent report even when asking about another tuning.

The following restriction makes a sharp comparison possible. Let $B$ be the old pair of columns. Remove the old pair from the one-cent held note from 30 to 180 ms and orthonormalise the result in cosine, sine order. Call the two columns $H$. Let $Q$ project onto the span of the old pair and all the columns in the first report. We consider observations of the form

$$
y=B\beta+aHd+v,\qquad a=0.241,\quad \|d\|_2=1,\quad Qv=0,\quad \|v\|=\rho=0.003.
$$

The known part after removing the old string is exactly $aHd$. Any phase direction $d$ is allowed. The missing sound $v$ can point anywhere outside the measured space. We chose the level to put a longer rival close to the error limit. The known part and the missing length can both be checked against the report. The earlier puzzle used a different observation.

The held fit is always possible. Of the 24 candidates of the wrong duration, 23 have error above 0.1145 on the whole family. For each, project $H$ off that candidate and the old ring. Multiply its smallest singular value by $a$ and subtract $\rho$ by the triangle inequality. The only remaining rival is the **two-cent smooth bend from 30 to 210 ms**. The old ring alone misses by at least $a$.

## The phase decides where to listen

Let $U$ be the two orthonormal columns of that rival after removing the old ring, and let $A=UU^*$ project onto them. The star takes inner products with columns. Define

$$
T=(I-Q)AH,\qquad F=U^*(I-Q)U.
$$

The squared error of the long fit is

$$
R^2=a^2\|(I-A)Hd\|^2+\rho^2
      -2a\langle Td,v\rangle-\|U^*v\|_2^2 .
$$

The first report tells us $d$. Two fixed readings against $U$ give the exact error by subtracting their squared sum from the reported energy. With the report in hand, one reading along $Td$ gives the cross term instead. The last term is between zero and $0.03\rho^2$ since $F$ has largest eigenvalue below 0.03.

In all our estimates we subtract $0.015\rho^2$ for that term. It costs at most the same amount in error. The midpoint of the two promised squared limits is $J=0.11^2+0.0001^2$. The distance to either limit is $L=2(0.11)(0.0001)=0.000022$. Any estimate of $R^2$ with error strictly below $L$ decides the promised question by comparison with $J$.

<details>
<summary>Why any one fixed reading can fail</summary>

Take any vector of weights $w$, with access even to the whole passage. Choose a unit pair $d$ perpendicular to $T^*w$. Now choose $v$ to be plus or minus $\rho Td/\|Td\|$. The first report and the fixed reply agree. The two linear terms in the squared errors are opposite, each of magnitude at least $2a\rho(0.153)$ since the smaller singular value of $T$ exceeds 0.153.

The checker bounds the first term uniformly by the two eigenvalues of $a^2 H^*(I-A)H$. Adding $\rho^2$ and subtracting the linear advantage gives less than $0.1099^2$ for one fit. Even dropping the entire missing-energy contribution and adding the linear disadvantage gives more than $0.1101^2$ for the other. This defeats an arbitrary rule for interpreting the fixed answer.

</details>

## Recovering the part that went by

Suppose we have discarded an initial set of samples $I$. To measure $t=Td$, fit $t$ **on the discarded samples** to the columns already used in the report, including the low pair. Let $e$ be the residual there, extended by zero on the tail.

The part we successfully fitted can be reconstructed from saved numbers. The remainder of the desired weights on the tail can be applied to the samples we kept. This gives $\langle t-e,v\rangle$. Only $\langle e,v\rangle$ is still in doubt.

Write $e=E_I d$ since the projection is linear. With the last 1,430 samples retained, $\|E_I\|<0.01481$ in operator norm. The worst error of the estimate of $R^2$ is bounded by

$$
2a\rho(0.01481)+0.015\rho^2=0.00002155026<L.
$$

<details>
<summary>How to cancel the unreported low string</summary>

Extend the prefix fit with the same coefficients over the whole passage, obtaining $p$. The original report does not give the inner products with the old ring. Adjust $p$ to be perpendicular to $B$ without changing its prefix. For this use the difference between the two one-cent held pairs starting at 30 ms and ending at 210 and 180 ms. Both difference columns vanish through 175 ms. Their matrix of correlations with $B$ is invertible.

Now $p$ belongs to the measured space perpendicular to $B$. The residual $e$ is perpendicular to every original column by the prefix fit. So $r=t-e-p$ is supported on the tail and is also perpendicular to $B$. Add the known $\langle p,aHd\rangle$ to the single new reading $\langle r,y\rangle$. The result is $\langle t-e,v\rangle$ as required.

The first usable sample of the stored tail is 3610, at 150.4167 ms. The argument assumes we kept only the original report and this contiguous suffix. Choosing scattered samples or saving other statistics would be a different experiment.

</details>

<details>
<summary>Make the two recordings that defeat a shorter buffer</summary>

Discard one more sample, leaving 1,429. Take $d=(6,-1)^\top/\sqrt{37}$. Form $e=E_I d$ for this longer discarded prefix and $\ell=Td-e$. The two vectors are perpendicular because $e$ is a least-squares residual. Both are perpendicular to the original columns. Use

$$
v_\pm=\rho\left(-\frac{\ell}{6\|\ell\|}
          \ \pm\frac{\sqrt{35}\,e}{6\|e\|}\right).
$$

The difference is confined to discarded samples. Use the same $\beta=(1,0)^\top$ in each recording. The table above gives their errors. Even unrestricted processing of the remaining samples cannot tell them apart.

</details>

## Make the choice while the note is still sounding

At 65 ms take the difference between the two running sums for a note starting at 30 ms and one starting at 60 ms. Give both the same pitch and end at 180 ms. The later gate has just finished rising. From now on the two waveforms are identical.

Do this with the falling and the held pitches, in cosine and sine. We now have four complete inner products. The unknown $v$ contributes zero to each because these differences belong to the original column space. The four equations determine the two low coefficients and the two held coordinates. In particular they tell us $d$. They come from sums already needed to form the original report.

We can now direct a measurement towards $Td$ using only the samples yet to arrive. Apply the same prefix construction, this time with just the first 840 samples discarded. The operator norm of $E_I$ is below 0.00068. This is why choosing earlier can save the whole buffer.

### Sixteen choices

Space 16 lines equally around the plane of $d$. Opposite directions on a line need the same measurement since we can change its sign afterwards. Choose the nearest line, represented by a unit vector $u$. Keep its index and accumulate the one sum for $u$ on the remaining windows. After receiving the report, make the correction described above and multiply by $d^\top u$.

The error now has two sources. We miss $E_I d$ on the prefix and $(T-E_I)(d-(d^\top u)u)$ in the remaining direction. These are perpendicular. Each lost vector is a prefix residual, perpendicular to every fitted prefix and zero on the tail. The norm of $T$ is below 0.15406. If the angular miss is $\theta$, a bound on the error in the squared score is

$$
2a\rho\sqrt{0.00068^2+0.15406^2\sin^2\theta}+0.015\rho^2.
$$

With sixteen lines $\theta\le\pi/32$. The bound is less than 0.000021994, just inside $L$. [Try the worst direction](../listen.html#buffer). The small margin here makes sixteen a mathematical minimum under the stated rule. A practical listener can use more choices or compute the weights directly.

<details>
<summary>Why no menu of fifteen can guarantee the decision</summary>

The rule in question chooses one of a fixed list of linear readings **using the first report** or information determined by it. The early choice just made meets this condition since it uses only $d$. Give a competing rule even the whole recording for taking its chosen sum. We place no lower bound here on arbitrary nonlinear streaming algorithms or a selector allowed to inspect extra evidence about $v$.

Project each proposed reading into the plane spanned by the two columns of $T$. Consider only completions $v$ in that plane. Among at most fifteen lines some gap is at least $\pi/15$. Its midpoint is at least $\pi/30$ from all the lines. The smaller singular value of $T$ is positive, so choose a unit $d$ with $Td$ pointing there. This fixes the entire first report and hence the chosen reading. A zero projection on the plane gives no information.

Let $w$ be the chosen projected unit direction, with sign adjusted so its cosine $c$ with $Td$ is nonnegative. Choose $h$ perpendicular to $w$ in the plane, towards $Td$. The two completions

$$
v_\pm=\rho\big(xw\pm\sqrt{1-x^2}\,h\big)
$$

have identical measured values. With $b=2a\rho\|Td\|$ and $D=a^2\|(I-A)Hd\|^2+0.985\rho^2-J$, their squared errors relative to $J$ are

$$
D-bcx\mp b\sqrt{1-c^2}\sqrt{1-x^2}
$$

up to $0.015\rho^2$ each. The checker gives $|D|<0.000052$ and $b>2a\rho(0.153)$.

* When $c\le0.9$ take $x=0$. The separation on either side of $D$ exceeds $L+0.015\rho^2+0.000052$.
* Otherwise take $x=D/(bc)$, with magnitude below 0.262. The common offset vanishes and $\sqrt{1-c^2}\ge\sin(\pi/30)$. Even allowing for the factor $\sqrt{1-x^2}$ the separation on either side exceeds $L+0.015\rho^2$.

The two promised decisions disagree. This argument also covers the zero projection by taking $c=0$.

</details>

## Checking the calculation

[The listener](../buffer.py) uses ordinary floating point. `python3 buffer.py` generates the indistinguishable recordings and runs all three strategies. [The tests](../tests/test_buffer.py) refit every candidate in the time domain and try directions on both sides of all sixteen choices.

[The independent checker](../buffer_bounds.py) uses integer bounds. Run `python3 buffer_bounds.py` with Python 3.10 or later. Neither program needs a recording or an external package.

<details>
<summary>How to check the bounds using small matrices</summary>

For each prefix form the Gram matrix of the old pair, the report columns and the rival pair, with zeros beyond the prefix. Before 175 ms only the two starts at each of the three slopes are distinct. Use the resulting fourteen columns including the old pair. On the whole passage use all twenty. Removing a column means subtracting its outer product of correlations divided by its squared length from the remaining Gram matrix. Every pivot used is checked positive.

Let $G=U^*H$. Write $M_I$ for the Gram matrix of the two rival columns on the prefix after removing the original columns there. Apply the same two by two change of basis that orthonormalises the rival **on the whole passage** after removing the old pair. Removing the old pair on the prefix has already accounted for that subtraction. On the whole passage the corresponding matrix is $F$.

Then $T^*T=G^\top F G$, $E_I^*E_I=G^\top M_I G$, and $U^*E_I=M_I G$. The last identity follows by taking inner products with the prefix residuals. It also gives $U^*(T-E_I)=(F-M_I)G$. These small matrices suffice to evaluate the two recordings and bound the norms by testing positive definiteness.

For the early choice the checker takes the determinant of the four start differences against the raw old and held columns. It exceeds $3\cdot10^{-7}$. Changing the held pair to $H$ is an invertible change of coordinates. A separate determinant checks the tail correction.

The [waveform enclosures](03p-bend.md) use units of $10^{-24}$ here, without the final rounding to $10^{-14}$. Taylor remainders, phase error and accumulated floors together cost less than $10^{-19}$ per entry. The two-cent frequency gets the same integer power check. The program adds $10^{-18}$ on each side of every mean product, rounds the matrix operations outwards at $10^{-36}$ and checks strict inequalities. The exact guarantees concern the mathematical model and exact input readings. They do not enclose the floating-point implementation on arbitrary microphone samples.

</details>

## Where this leaves a live listener

The early cancellation relies on the known part of the passage being in the held plane. A player can move the bar during the attack. The low string may beat or the tuning may drift. On a different report, the demonstration declines the decision.

[Was that another pick?](03s-transfer.md) tries several moving partials, an uncertain instrument and a clock that can be wrong by a millisecond. There the reason to choose a reading early is to compare specific predictions while samples are arriving.

*Research note developed with OpenAI Codex using generated observations.*

[Notebook](../NOTEBOOK.md) · [What should we measure a second time?](03q-reread.md) · [Index](../README.md)
