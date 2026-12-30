# Reading paths

These are starting points and antecedents. The elementary examples here make no claim of priority.

## Shapes on a musical circle

- [Mandereau, Ghisi, Amiot, Andreatta and Agon, *Discrete phase retrieval in musical structures*](https://doi.org/10.1080/17459737.2011.608820). Compare the triangles in Figure 2 with [the drummer's counts](studies/00a-rhythm.md). Check whether a given comparison allows reflection. Keeping the direction of time matters for the next attack.
- [Keleti and Kolountzakis, *On the determination of sets by their triple correlation in finite cyclic groups*](https://arxiv.org/abs/math/0603415). Corollary 1.1 classifies the lengths at which triples always suffice when the listener has every offset.
- [Babanskyy, *Binary Reconstruction from the Fourth Deck*](https://hexagonmath.org/2610.00616v1) and [Five-Spots, *Binary and three-valued reconstruction from higher autocorrelations on finite abelian groups*](https://aixiv.online/pdf/2612.12749). Two recent manuscripts on the global step of [the window proof](studies/00b-window.md#from-all-four-hit-counts-to-a-rotation). Our question limits how far apart the required hits can lie.

## Hearing a piano

- [Weinreich, *The coupled motion of piano strings*, section on mistuning](https://www.speech.kth.se/music/5_lectures/weinreic/mistuned.html). Why a resonance of a coupled pair need not belong to either string by itself. Compare the lossless model in [Study 2](studies/02-bridge.md).
- [Ortiz-Berenguer and colleagues, *Improved method for extraction of partial’s parameters in polyphonic transcription of piano higher octaves*](https://dafx.de/paper-archive/2005/P_088.pdf). See section 2.2 for the problem of pairing unison peaks. [Study 1](studies/01-strings.md) asks what exact unpaired peaks would imply.
- [Rigaud, David and Daudet, *A parametric model and estimation techniques for the inharmonicity and tuning of the piano*](https://www.institut-langevin.espci.fr/biblio/2020/3/5/916/files/2013_a_parametric_model_and_estimation_techniques_for_the_inharmonicity_and_tuning_of_the_piano.pdf). A route from monophonic or polyphonic recordings to parameters across the keyboard. Which departures of individual strings from a smooth curve would survive?

## Recovering a quantity from partial data

- [Fraiman, Moreno and Ransford, *A quantitative Heppes Theorem and multivariate Bernoulli distributions*](https://arxiv.org/abs/2201.07628). Finitely supported distributions viewed through projections. For [Study 1](studies/01-strings.md), think of each slope and intercept as one point.
- [Rife and Boorstyn, *Single tone parameter estimation from discrete-time observations*](https://doi.org/10.1109/TIT.1974.1055282). A statistical counterpart to the deterministic calculation in [Study 3](studies/03-duration.md).
- [Ettehad and Foucart, *Instances of Computational Optimal Recovery: Dealing with Observation Errors*](https://arxiv.org/abs/2004.00192). For [the four-reading problem](studies/03a-fresh.md), compare the worst error of a linear estimate with the ambiguity left by two histories sharing exactly the same data.
- [Boyd, *Least-norm solutions of undetermined equations*, slides on QR](https://see.stanford.edu/materials/lsoeldsee263/08-min-norm.pdf#page=8). In [the fading unison](studies/03b-overlap.md) a minimum-norm vector measures how sensitive the half-power decision is to errors in the recording.

- [Golub and Pereyra, *Separable nonlinear least squares: the variable projection method and its applications*](https://doi.org/10.1088/0266-5611/19/2/201). In [the damper study](studies/03c-contact.md) we can eliminate the unknown initial levels and phases for each candidate time and strength.
- [Ray and Nataraj, *A New Strategy For Selecting Subdivision Point In The Bernstein Approach To Polynomial Optimization*](https://interval.louisiana.edu/reliable-computing-journal/volume-14/reliable-computing-14-pp-117-137.pdf#page=6). For the same study, look for bounds on a polynomial over a box and how they improve with subdivision.
- [Boyd and Vandenberghe, *Convex Optimization*, section 2.5.1](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf#page=60). In [the two-sample problem](studies/03d-phase.md), separate a set of possible waveform differences from a cube of errors. The separating plane tells us how to weight the readings.
- [Parks and McClellan, *Chebyshev Approximation for Nonrecursive Digital Filters with Linear Phase*](https://ieeexplore.ieee.org/abstract/document/1083419). A filter-design perspective on balancing the peaks of an error curve over a frequency band. The four-reading calculation uses the third Chebyshev polynomial directly.
- [MIT 6.046J, lecture 15](https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/0013aa51920e6d02da1e3630bdc678b3_MIT6_046JS15_writtenlec15.pdf). Look for difference constraints, the graph behind [Study 4](studies/04-drift.md).
- [Huan, Jagalur and Marzouk, *Optimal experimental design: Formulations and computations*](https://arxiv.org/abs/2407.16212). How to value a measurement when you can choose what to observe.
- [Li, Lee and Bresler, *Optimal Sample Complexity for Blind Gain and Phase Calibration*](https://arxiv.org/abs/1512.07293). In [the room study](studies/02b-room.md) the unobserved bridge amplitudes live in a known hyperplane and the room scales its coordinates. The note gives a direct proof for that special case.

## From a few samples to a common spectrum

- [Plonka, Stampfer and Keller, *Reconstruction of Stationary and Non-stationary Signals by the Generalized Prony Method*, section 3](https://num.math.uni-goettingen.de/plonka/pdfs/general-Prony-revised-sw.pdf#page=11). For [the calibration](studies/05a-transfer.md), look for cosine sums, Chebyshev polynomials and a polynomial whose roots reveal the frequencies.
- [Higham, *Eigenvalue Inequalities for Hermitian Matrices*](https://nhigham.com/2021/03/09/eigenvalue-inequalities-for-hermitian-matrices/). Weyl monotonicity explains why one changed spring can impose a total allowance on the movement of several resonances.

## Why these little puzzles?

[Which count spills the water?](https://github.com/ragesoss/gimme-something-with-a-beat/blob/main/research/protonk-2026-12-30.md) The 30 December review follows a pair of drum strokes through a pool simulation and tests three ideas for listening and playing.

Protonk's research repositories suggested a way to write about these problems. Let the reader try a decision before revealing what the observations have hidden.

- [Landfall, *Which Number Should Dido Send?*](https://github.com/Protonk/landfall/blob/0ae637a90ae33828bc557e74b4085e2343cd1427/papers/optimal-recovery/WHICH-NUMBER-SHOULD-DIDO-SEND.md). Compare a minimax estimate today with what its recipient will need to keep listening.
- [Landfall, *What a Return Remembers*](https://github.com/Protonk/landfall/blob/0ae637a90ae33828bc557e74b4085e2343cd1427/papers/return-remembers/WHAT-A-RETURN-REMEMBERS.md). What can the receiver already infer? Consider which key the listener can identify in [Study 5](studies/05-album.md).
- [Toromi, *Two signed Fourier observables*, sections 5–7](https://github.com/Protonk/toromi/blob/d057c9b6ae80e2086d0f9bee5a69ebe109687915/paper/signed-fourier-observable.rst#L286-L433). Two states can have the same mode energies yet give different answers to a signed question. Our opening sign comparison is an elementary musical analogue.
- [Swirl, notebook](https://github.com/Protonk/swirl/blob/a5f42ec8282a712bf87f683ad3251073f988b2f8/NOTEBOOK.md). Read A and C with an ear for lost labels and for two measurements that share an error.

[Back to the studies](README.md)
