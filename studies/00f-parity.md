# Two stretches and a switch

Imagine that every attack flips a light. Watch for one pulse. Look away for three pulses, with the switch disconnected. Reconnect it for four more pulses. Is the light on?

Start with the light off each time. Try this once from every starting pulse of the loop. Keep just the **number of times the light ends up on**.

```text
             123456789012
C            x..x...x....
D            x....x...x..
listen here     x???xxxx
```

Starting at pulse 4, C flips the light at 4 and 8. D flips it only at 10. Over all twelve starts, C leaves the light on **seven** times, D **eleven**.

[Turn the two arcs](../rhythm.html#parity) · [Check the counts](../rhythm.py)

One stretch could never tell these directions apart. Reversing a loop just reverses the list of hits inside each stretch and permutes the starts. Two stretches give a surprisingly complete account of the rhythm.

**Switch theorem.** Take any binary loop of known length $m\ge6$. Select one or two stretches of consecutive pulses, with the whole selection including any gap fitting inside

$$
k=\lfloor 2m/3\rfloor
$$

consecutive pulses. Count the starts with an odd number of hits in the selection. Keep one such tally for **each** choice of lengths and gap. Together the tallies determine the loop up to rotation. The width $k$ is sharp.

The lower bound is immediate from the [three unequal gaps](00b-window.md#three-hits-force-the-width). At width $k-1$ the two directions have identical tallies of every complete passage, down to the last rest. Each switch tally is a sum of some of those passage counts.

## Four ends of two stretches

Write $x_i=1$ for a hit and $x_i=0$ for a rest. Give the switch a sign just **before** each pulse.

$$
s_0=1,\qquad s_{i+1}=(-1)^{x_i}s_i.
$$

After one turn the sign has been multiplied by $\epsilon=(-1)^h$, where $h$ is the number of hits. The one-pulse tally gives $h$. Thus two loops with the same tallies have the same rule $s_{i+m}=\epsilon s_i$. In either case the signs repeat after $2m$ pulses.

On a stretch beginning at offset $a$ and ending just before $b$, the product $s_{i+a}s_{i+b}$ is $-1$ exactly when there are an odd number of hits. Multiply two such products. For $0\le a\le b\le c\le d\le k$ and tally $T$ on $[a,b)$ and $[c,d)$ together,

$$
\sum_{i=0}^{m-1}s_{i+a}s_{i+b}s_{i+c}s_{i+d}=m-2T.
$$

Equal endpoints cancel, leaving one stretch or none. The empty selection has tally zero. Sorting any four offsets and pairing neighbours therefore supplies **every four-point product sum in $k+1$ positions**. We gain one position because a stretch of $k$ pulses has its final boundary just after the last pulse. We also have all pair sums. Fold the endpoints modulo $m$, keeping a factor $\epsilon$ for each shift by $m$. The shorter arc between them spans at most $\lfloor m/2\rfloor$ steps.

For the rest of the proof take product sums over $2m$ starts. This doubles each sum. No initial switch setting has to be known.

## From local to global

Let $s,t$ be two such sign sequences and $D$ the difference of their four-point sums. Moving one position by $m$ multiplies $D$ by $\epsilon$. We can fold onto the $m$-circle whether the switch returns to its starting state or changes state. Put $W=k+1$ and $B=m-W$. Then $3B<m$.

The [two-pair proof](00d-pairs.md#how-little-room-a-disagreement-has) applies with a small change. Here are the details needed to use it for either sign.

* A repeated position after folding leaves a pair sum or a constant, so it cannot give a disagreement. At a disagreement each folded gap is at most $B$. Choose the least gap $p$ over all disagreements, and the opposite gap $q$ in that example. As before, $H(r)=D(0,p,r,r+q)$ has period $m$ and can be nonzero only for $m-q-B\le r\le p+B$. Its transform has fewer than $p$ zeros.
* Use $u=s,v=t$ **directly** in the [pair product calculation](00d-pairs.md#the-shorter-pairs-control-the-longer-ones). Skip the half-turn subtraction, which would give zero for $\epsilon=1$. The calculation only needs $s_i s_{i+j}$ and $t_i t_{i+j}$ to have period $m$. Both do, since $\epsilon^2=1$.
* Consequently all products at spacings below $p$ have their frequencies among the zeros of $\widehat H$. [Squaring a linear combination of translates](00d-pairs.md#why-the-next-pair-cannot-escape) gives the same restriction at spacing $p$, a contradiction.

So the two sign sequences agree in all second and fourth product sums. There is a final difficulty. Those sums allow a global change of sign. We have no triple sums, and even the mean could vanish.

## Recovering a circle of signs

**Lemma.** On a cyclic group of any finite order, two sequences of signs with identical second and fourth product sums at all offsets differ by a rotation and possibly an overall sign.

We adapt the [cyclic reconstruction argument and its sources](00b-window.md#from-all-four-hit-counts-to-a-rotation). In the following argument $N$ is the circle length. Reduce to a common primitive period as there, dividing both sets of sums by the repeat count. By the Fourier product formula the supports agree and generate the circle. On the common support $S$ let $\rho=\widehat t/\widehat s$. Each ratio has modulus one, and the ratios multiply to one on any zero-sum list of **two or four** supported frequencies.

### Why only signs remain after a rotation

For each positive integer $j$, invert $\rho^j\widehat s$ on $S$, with zeros elsewhere. The result $v_j$ is real by conjugate symmetry. Its second and fourth sums agree with those of $s$. In particular

$$
\sum_i (v_j(i)^2-1)^2=0.
$$

Every $v_j$ is itself a sequence of signs. There are only finitely many such sequences, so two powers give the same one. Each $\rho(a)$ is a root of unity.

At a frequency $a$ of additive order $d$, the ratio belongs to the cyclotomic field $\mathbb Q(\zeta_d)$. Every root of unity there is a signed $d$th root. For every **odd** $u$ coprime to $d$, conjugating by $\zeta_d\mapsto\zeta_d^u$ gives $ua\in S$ and $\rho(ua)=\rho(a)^u$. Oddness preserves the possible minus sign even when $d$ is odd.

The four-factor rule makes $R(a-b)=\rho(a)/\rho(b)$ well defined on $S-S$. For any integer $j$, choose $u$ odd with $u,u+2j$ coprime to $d$. This avoids at most two residues at each odd prime divisor, so the Chinese remainder theorem supplies $u$. Subtracting $ua$ from $(u+2j)a$ gives

$$
R(2ja)=\rho(a)^{2j}.
$$

These are characters on the subgroups generated by the $2a$. They agree on intersections. The [common rotation](00b-window.md#align-the-even-multiples) obtained by the generalised Chinese remainder theorem makes $R$ one on all these subgroups. Now $\rho(a)^2=R(2a)=1$ by conjugate symmetry.

### Why one overall sign suffices

Write $N=2^r M$ with $M$ odd and use frequency coordinates $(a,b)$ modulo $2^r$ and $M$. When $r=0$ there is already only one sign for each $b$. Otherwise some supported frequency has odd first coordinate. Its double generates a subgroup containing every $(2j,0)$. Thus signs agree for a given $b$ and parity of $a$.

If both parities occur at some $b$, take a supported even coordinate $a$ there. Every odd first coordinate occurs at that $b$ by conjugacy, using an odd unit equal to one modulo $M$. In particular $(a+1,b)$ occurs. The ratio of the odd sign to the even sign is $R(1,0)$ wherever both occur. A half-turn, if needed, makes it positive. This leaves **one sign per occupied $b$**.

Invert the first coordinate. Each physical row of length $M$ is a row of signs. Its Fourier coefficients in the remaining coordinate differ between the two sequences only by the sign for each $b$. Every row sum is odd, hence nonzero. Choose the overall sign so that the coefficients at $b=0$ agree in every row.

Change each row $s$ to the binary row $F=(1+s)/2$ and make the same change to its partner. The row transforms still agree up to signs, including equality at zero. Their squares agree, so the cyclic self-convolutions agree. At position $2j$, unequal partners in $F*F$ occur in pairs. The only equal partner is $(j,j)$ since $M$ is odd. Thus $(F*F)(2j)$ modulo two is the bit $F(j)$. Every row is recovered. This proves the lemma.

Finally $s_i s_{i+1}=(-1)^{x_i}$. The overall sign disappears and the rotation simply rotates the original instructions. This proves the switch theorem.

## What the drummer could keep

For the [six-hit pair](00a-rhythm.md), select the first pulse and pulses 3 through 5. The two tallies are **2 and 10**. A drummer who knows these are the only two possibilities can keep that one number from a complete repeat. Later, after hearing `x...x`, the drummer knows which continuation to play. The theorem for arbitrary loops uses a whole collection of numbers and recovers no downbeat.

Suppose the player repeats A or repeats B for $r$ bars. We have the pulse grid and the bar boundaries. We can even lose the starting phase independently in each bar. Count cyclically **within each bar** and accumulate a single total $S$. Allow both extra and missed attacks, each changing one bit. How many errors can we afford?

Each pulse belongs to exactly four of the twelve selections. One error changes a bar's tally by at most four. With $e$ errors anywhere, including several in one bar,

$$
S\le 2r+4e\quad\text{for A},\qquad S\ge 10r-4e\quad\text{for B}.
$$

**With fewer errors than bars, identification is certain.** Below $6r$ choose A, above it choose B. For two bars and exactly one error the [exhaustive check](../tests/test_rhythm_parity.py) gives 6 or 8 for A and 16 or 18 for B. No need to know which bar was damaged.

The guarantee is sharp even for a listener who keeps every pulse. Lose pulse 6 of A or pulse 12 of B in each bar. The observed loops become identical. Both tallies are now **6** per bar. This also shows why a shifted attack deserves care. Moving a hit to an empty neighbouring pulse costs two errors in this model. The guarantee concerns recognising the part from past bars. Locating the player in the current bar still requires [recent ordered pulses](00a-rhythm.md#when-to-come-back-in).

## A pulse to spare?

Here are the first sufficient widths when we separate loops by the parity of their hit count. Run `python3 rhythm.py --parity --through 24` to reproduce the [finite check](../tests/test_rhythm_parity.py).

| Pulses | Even hits | Odd hits |
|---:|---:|---:|
| 6 | 3 | 4 |
| 7 | 4 | 4 |
| 8 | 4 | 5 |
| 9 | 6 | 6 |
| 12 | 7 | 8 |
| 16 | 9 | 10 |
| 18 | 11 | 12 |
| 20 | 12 | 13 |
| 24 | 15 | 16 |

The three-hit construction settles the odd-hit column for every length. For odd $m$, exchanging all hits and rests gives the same obstruction with an even number of hits. It preserves ties because each selection of odd size changes its tally from $T$ to $m-T$, while even sizes keep their tallies.

That leaves **even length and even hit count**. Through 24 pulses these loops always save exactly one pulse. [The half-turn argument](00g-halves.md) proves the saving at every even length from six on.

*Proof and examples developed with OpenAI Codex. The proof is supplied for review. The enumeration concerns exact binary loops with a known pulse grid.*

[A delayed copy of the loop](00e-delays.md) · [Next · Why an even rhythm saves a pulse](00g-halves.md) · [Index](../README.md)
