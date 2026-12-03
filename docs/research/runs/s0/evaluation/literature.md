# Literature check: evaluation variance vs training variance (checked 3 Dec 2026)

Labels: **[E]** evaluation variance (noise from the hands/deals when two fixed agents are compared);
**[T]** training variance (noise from the training run itself: different seeds give different agents);
**[G]** general statistics. "Checked" means the claim was read in the fetched paper and is quoted below.
"Bibliographic only" means authors, venue and DOI were verified (Crossref or publisher metadata) but the
full text was not fetched.

## Headline findings

1. The review's "Gibson et al. 2012 (NIPS) averaged over five runs" is **correct in substance**: the NIPS 2012
   paper averages every MCCFR data point over five runs with different random seeds and draws 95% CI error
   bars. But the NIPS paper has **four authors (Gibson, Burch, Lanctot, Szafron), not Bowling**. The
   five-author list (Gibson, Lanctot, Burch, Szafron, Bowling) belongs to the AAAI 2012 paper, which
   **also** averages over five runs with 95% CI error bars. Neither reports a numeric between-run SD or
   variance, and neither justifies the choice of five. Both measure **training variance** (exploitability
   of the trained strategy in the abstract game, not match results).
2. No checked poker *system* paper (Libratus, Pluribus, DeepStack) replicates training. Each trains one
   agent and reports only evaluation variance (AIVAT for DeepStack and Pluribus; raw chips with an i.i.d.
   assumption for Libratus). The MCCFR *algorithm* papers that do replicate training use 5, 20 or 100 runs,
   always in small games or subgames, and measure exploitability.
3. The ML methodology papers agree that 3 to 5 seeds are too few for reliable claims. Concretely: Colas et
   al. 2019: "Using the t-test or the Welch's t-test with small sample sizes (<5) usually leads to high false
   positive rate". Patterson et al. 2024: "in almost all cases 5 runs is insufficient to make strong claims".
   Agarwal et al. 2021: per-task bootstrap CIs need 20-30 runs, and with 3 runs bootstrap CIs undercover.

## 1. Gibson et al. 2012 (two papers)

**1a. NIPS 2012 [T].** Richard Gibson, Neil Burch, Marc Lanctot, Duane Szafron. "Efficient Monte Carlo
Counterfactual Regret Minimization in Games with Many Player Actions." *Advances in Neural Information
Processing Systems 25* (NIPS 2012). No DOI or arXiv id.
https://proceedings.neurips.cc/paper/2012/hash/3df1d4b96d8976ff5986393e8767f5b2-Abstract.html
(PDF: https://proceedings.neurips.cc/paper_files/paper/2012/file/3df1d4b96d8976ff5986393e8767f5b2-Paper.pdf).
Checked. The five runs appear in Section 5 ("Experimental results"), in the text and in three figure captions:
- Text, preliminary tests: "Each data point is averaged over five runs of AS." "The ε = 0.05 and β = 10^5
  or 10^6 profiles are the least exploitable profiles within statistical noise (not shown)."
- Text, main results: "For each game, we ran each of CS, ES, OS, and AS five times, measured the abstract
  game exploitability at a number of checkpoints, and averaged the results."
- Figure 1 caption: "data points are averaged over five runs with different random seeds. Error bars in (b)
  indicate 95% confidence intervals." Figure 1(a) has no error bars.
- Figure 2 caption: "data points are averaged over five runs with different random seeds. Error bars
  indicate 95% confidence intervals."
- Figure 3 caption: "Data points are averaged over five runs with different random seeds and error bars
  indicate 95% confidence intervals."
- Error bars: yes, 95% CIs, graphical only. The paper reports no numeric between-run SD or variance, does
  not say how the CI was computed (t or normal), and does not justify n = 5.
- Kind: [T]. The metric is the exploitability of the trained strategy in the abstract game, so the spread
  comes from the randomness of the MCCFR sampling. (Inference: exploitability is computed by best response,
  so there is no evaluation noise in this metric.)
- Citation flags: (i) the author list has no Bowling. (ii) The NeurIPS site and its BibTeX list the authors
  as Burch, Lanctot, Szafron, Gibson, which disagrees with the PDF; use the PDF order (Gibson first).
  (iii) The NeurIPS metadata gives pages 1880-1888. A search snippet attributes 1889-1897 to DBLP, which
  could not be fetched (bot wall). Cite without page numbers, or with 1880-1888 from the publisher.

**1b. AAAI 2012 [T].** Richard Gibson, Marc Lanctot, Neil Burch, Duane Szafron, Michael Bowling.
"Generalized Sampling and Variance in Counterfactual Regret Minimization." *Proceedings of the AAAI
Conference on Artificial Intelligence* 26(1):1355-1361, 2012. DOI 10.1609/aaai.v26i1.8241.
https://ojs.aaai.org/index.php/AAAI/article/view/8241. Checked.
- Text: "Next, we performed five runs for each of MCCFR and Algorithm 1, each under the same sampling schemes
  Q described above." "For both Goofspiel(7) and hold'em, the improvement was statistically significant."
- Figure 3 caption: "Exploitability over time of strategies computed by MCCFR and by Algorithm 1 using
  identical sampling schemes Q, averaged over five runs. Error bars indicate 95% confidence intervals at each
  of the five averaged data points."
- The "variance" in the title is the variance of the sampled counterfactual-value estimator inside a run.
  The paper reports it from one test run in Goofspiel(6): "the average variances were 0.295 for MCCFR and
  0.133 for Algorithm 1". That within-run variance drives between-run variance, but it is a different
  quantity.

## 2. Henderson et al. 2018 [T]

Peter Henderson, Riashat Islam, Philip Bachman, Joelle Pineau, Doina Precup, David Meger. "Deep
Reinforcement Learning that Matters." *Proceedings of the AAAI Conference on Artificial Intelligence*
32(1), 2018. DOI 10.1609/aaai.v32i1.11694. arXiv:1709.06560.
https://ojs.aaai.org/index.php/AAAI/article/view/11694. Checked (arXiv v3).
- The 5 vs 5 experiment: "We perform 10 experiment trials, for the same hyperparameter configuration, only
  varying the random seed across all 10 trials. We then split the trials into two sets of 5 and average these
  two groupings together." Figure 5 caption (TRPO, HalfCheetah-v1): "The average 2-sample t-test across
  entire training distribution resulted in t = -9.0916, p = 0.0016."
- Finding: "the variance between runs is enough to create statistically different distributions just from
  varying random seeds." It also notes the common practice of selecting the top N trials or averaging
  "over only small number of trials (N < 5)", which "can be potentially misleading".
- On how many seeds: "While there can be no specific number of trials specified as a recommendation, it is
  possible that power analysis methods can be used to give a general idea".
- Recommendations: "many trials must be run with different random seeds when comparing performance";
  "it is important to perform proper significance testing"; bootstrap CIs and bootstrap power analysis
  "are possible ways to gain insight into the number of trial runs necessary"; report all hyperparameters,
  implementation details, setup and evaluation methods. Tests demonstrated: the 2-sample t-test, the
  Kolmogorov-Smirnov test and bootstrap percent differences.
- Its own experiments use "five experiment trials for each evaluation", each with a different preset seed.

## 3. Agarwal et al. 2021 [T]

Rishabh Agarwal, Max Schwarzer, Pablo Samuel Castro, Aaron Courville, Marc G. Bellemare. "Deep
Reinforcement Learning at the Edge of the Statistical Precipice." *Advances in Neural Information
Processing Systems 34* (NeurIPS 2021), pp. 29304-29320. arXiv:2108.13264.
https://proceedings.neurips.cc/paper_files/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html.
Checked (arXiv v4; pages from NeurIPS BibTeX).
- Table 1 recommendations: "Interval estimates via stratified bootstrap confidence intervals"; "Performance
  profiles (score distributions)"; "Interquartile Mean (IQM) across all runs"; "report average probability
  of improvement and optimality gap." Probability of improvement averages P(X_m > Y_m) over tasks, each
  estimated with the Mann-Whitney U statistic (Appendix, Eq. A.2), and it "does not account for the size of
  improvement".
- Few runs: "Statistical concerns cannot be satisfactorily addressed with few runs." "3-5 runs is a small
  sample size for bootstrapping: on Atari 100k, for achieving true coverage close to 95%, such CIs require
  at least 20-30 runs per task (Figure A.18) as opposed to 5-10 runs for stratified bootstrap CIs for
  aggregate metrics". Figure 6 caption: "with 3 runs, bootstrap CIs underestimate the true 95% CIs".
  Percentile CIs "provide good interval estimates for as few as N = 10 runs". Their survey: prior Atari
  100k results "computed mostly from 3 ... or 5 runs".
- On tests: "we emphasize using statistical thinking but avoid statistical significance tests (e.g.,
  p-value < 0.05) because of their dichotomous nature".
- Caveat for our use (inference): the few-run remedies gain power by pooling N runs across M tasks. With
  one task (one format), stratification adds nothing and the paper's own figure is 20-30 runs per task.

## 4. AIVAT, Burch et al. 2018 [E]

Neil Burch, Martin Schmid, Matej Moravčík, Dustin Morrill, Michael Bowling. "AIVAT: A New Variance
Reduction Technique for Agent Evaluation in Imperfect Information Games." *Proceedings of the AAAI
Conference on Artificial Intelligence* 32(1):949-956, 2018. DOI 10.1609/aaai.v32i1.11481.
https://ojs.aaai.org/index.php/AAAI/article/view/11481. An earlier version, arXiv:1612.06915, has four
authors (no Morrill). Checked (both versions).
- What it reduces: the variance of the estimated value of a game outcome for given agents. It uses "an
  arbitrary heuristic estimate of state value, as well as the explicit strategy of a subset of the agents"
  and "reduces the variance both from choices by nature and by players with a known strategy". This is
  [E] only and does nothing about training variance.
- Unbiased: "a low variance, provably unbiased value assessment tool"; "We prove that AIVAT is unbiased"
  (Lemma 1: each correction term has expectation 0). The value function affects only how much variance is
  removed, not the bias.
- Reported reductions in standard deviation:
  - Leduc self-play with both strategies known: "a little less than 99.9%"; with one: 99.8%.
  - Leduc against a call/raise agent: "48% to 75%".
  - HUNL with a value function from a low-quality abstraction and one agent's strategy: "a bit more than a
    68% reduction" (arXiv abstract: "more than a factor of 10" fewer hands).
  - DeepStack against professionals: "reducing the standard deviation by 85% and producing 20 sigma
    significance"; abstract: "requires 44 times fewer games to draw the same statistical conclusion".
- Citation flags: (i) the AAAI proceedings spell the name "Morill"; the author is Dustin Morrill.
  (ii) The AAAI conclusion carries over "three times reduction in standard deviation allows us to achieve
  the same statistical significance with ten times less data" and then says "A factor of forty", which is
  inconsistent. Cite the numbers from the results sections. (iii) The validations in the paper are heads-up
  only (Leduc, HUNL).

## 5. MCCFR and poker training-run variance

| Source | Training replicated? | How reported | Kind |
|---|---|---|---|
| Lanctot, Waugh, Zinkevich, Bowling 2009 | Not stated | Figure 1 convergence curves, no error bars, run count not given | [T] |
| Gibson et al. 2012 (both papers) | 5 runs | Mean, 95% CI error bars | [T] |
| Schmid et al. 2019 (VR-MCCFR) | 100 runs | 5th-95th percentile ribbons (Leduc) | [T] |
| Davis, Schmid, Bowling 2020 | 20 runs | Mean, 95% CI bands | [T] |
| Brown, Sandholm 2019 (DCFR) | 100 runs (HUNL subgame MCCFR) | Average only | [T] |
| Libratus 2018 | No (one agent) | Hands, 95% CI, i.i.d. p-value | [E] |
| Pluribus 2019 | No (one blueprint) | AIVAT, SE, one-tailed t test | [E] |
| DeepStack 2017 | No (one set of networks) | AIVAT, 95% CI | [E] |

- **Lanctot et al. 2009.** Marc Lanctot, Kevin Waugh, Martin Zinkevich, Michael Bowling. "Monte Carlo
  Sampling for Regret Minimization in Extensive Games." *NIPS 22* (2009), pp. 1078-1086.
  https://proceedings.neurips.cc/paper/2009/hash/00411460f7c92d2124a67ea0f4cb5f85-Abstract.html. Checked.
  The Figure 1 caption and Section 5 do not give a number of runs or show error bars. The authors' corrected
  version and errata are on Bowling's publication page, because the proceedings version contained an error.
- **VR-MCCFR.** Martin Schmid, Neil Burch, Marc Lanctot, Matej Moravčík, Rudolf Kadlec, Michael Bowling.
  "Variance Reduction in Monte Carlo Counterfactual Regret Minimization (VR-MCCFR) for Extensive Form Games
  Using Baselines." *AAAI* 33(01):2157-2164, 2019. DOI 10.1609/aaai.v33i01.33012157. arXiv:1809.03057.
  Checked (arXiv and AAAI PDF). Figure 3: "The ribbons show 5th and 95th percentile over 100 runs."
  Abstract: "VR-MCCFR brings an order of magnitude speedup, while the empirical variance decreases by three
  orders of magnitude" (this is the within-run estimator variance).
- **Davis et al. 2020.** Trevor Davis, Martin Schmid, Michael Bowling. "Low-Variance and Zero-Variance
  Baselines for Extensive-Form Games." *ICML 2020*, PMLR 119:2392-2401. arXiv:1907.09633.
  https://proceedings.mlr.press/v119/davis20a.html. Checked: "All results in this paper are averaged over
  20 runs, with 95% confidence intervals shown as error bands (often too narrow to be visible)."
- **DCFR (added).** Noam Brown, Tuomas Sandholm. "Solving Imperfect-Information Games via Discounted Regret
  Minimization." *AAAI* 33(01):1829-1836, 2019. DOI 10.1609/aaai.v33i01.33011829. arXiv:1809.04040.
  Checked: for the HUNL subgame MCCFR experiments, "The displayed results are the average of 100 different
  runs." No error bars are mentioned in the text.
- **Libratus.** Noam Brown, Tuomas Sandholm. "Superhuman AI for heads-up no-limit poker: Libratus beats top
  professionals." *Science* 359(6374):418-424, 2018. DOI 10.1126/science.aao1733. Checked (author PDF).
  - Humans: a 120,000-hand match over 20 days; "147 mbb/game, with 99.98% statistical significance and a P
    value of 0.0002 (if the hands are treated as independent and identically distributed)". Note 57
    explains the caveat.
  - AI matches: "We report average win rates followed by the 95% confidence interval" (for example 63 ± 28
    mbb/game against Baby Tartanian8).
  - The paper names no variance-reduction estimator. The AIVAT paper says Libratus "used more basic
    variance reduction methods".
- **Pluribus.** Noam Brown, Tuomas Sandholm. "Superhuman AI for multiplayer poker." *Science*
  365(6456):885-890, 2019. DOI 10.1126/science.aay2400. Checked (author PDF).
  - Method: "In all experiments, we used the variance-reduction technique AIVAT ... and measured statistical
    significance at the 95% confidence level using a one-tailed t test".
  - 5 humans + 1 AI: 10,000 hands over 12 days, "48 mbb/game (with a standard error of 25 mbb/game)",
    p = 0.028.
  - 1 human + 5 AI: 10,000 hands, 32 mbb/game (SE 15), p = 0.014.
  - Training: "The blueprint strategy for Pluribus was computed in 8 days on a 64-core server for a total of
    12,400 CPU core hours". This is one run, with no replication.
  - The main text describes no separate validation of AIVAT for six-max. The supplement was not checked.
- **DeepStack.** Matej Moravčík, Martin Schmid, Neil Burch, Viliam Lisý, Dustin Morrill, Nolan Bard, Trevor
  Davis, Kevin Waugh, Michael Johanson, Michael Bowling. "DeepStack: Expert-level artificial intelligence in
  heads-up no-limit poker." *Science* 356(6337):508-513, 2017. DOI 10.1126/science.aam6960.
  arXiv:1701.01724. Checked (arXiv).
  - 44,852 games against 33 players. Raw result: 492 mbb/g, "over 4 standard deviations". With AIVAT:
    486 mbb/g, "over 20 standard deviations", and "an impressive 85% reduction in standard deviation".
  - One trained set of networks, with no training replication.

## 6. Training variance in ML benchmarks

- **Bouthillier et al. 2021 [T, plus data-sampling variance, the analogue of E].** Xavier Bouthillier, Pierre
  Delaunay, Mirko Bronzi, Assya Trofimov, Brennan Nichyporuk, Justin Szeto, Naz Sepah, Edward Raff, Kanika
  Madan, Vikram Voleti, Samira Ebrahimi Kahou, Vincent Michalski, Dmitriy Serdyuk, Tal Arbel, Chris Pal,
  Gaël Varoquaux, Pascal Vincent. "Accounting for Variance in Machine Learning Benchmarks." *Proceedings of
  Machine Learning and Systems 3* (MLSys 2021). arXiv:2103.03098.
  https://proceedings.mlsys.org/paper_files/paper/2021/hash/0184b0cd3cfb185989f858a1d9f5c1eb-Abstract.html.
  Checked (arXiv v1).
  - It separates the sources "data sampling, parameter initialization and hyperparameter choice". The
    hyperparameter-optimization methods "induce on average as much variance as the commonly studied weights
    initialization".
  - Recommendations: "As many sources of variation as possible should be randomized whenever possible";
    decisions "should not build solely on comparing average performance but account for variance"; use
    "a high-enough probability that in one run an algorithm outperforms another".
  - Criterion: conclude that A beats B if P(A > B) - CI_min > 0.5 (significant) and P(A > B) + CI_max > γ
    (meaningful). The CI comes from the "non-parametric percentile bootstrap", with "γ = 0.75".
  - Single-point comparison: "high false positives (≈ 10%) and high false negatives (≈ 75%)".
  - Flag: the arXiv PDF header says "Proceedings of the 3rd MLSys Conference, Austin, TX, USA, 2020" (a
    template leftover). The published venue is MLSys 2021. The author lists differ slightly between the arXiv
    and MLSys pages.
- **Colas, Sigaud, Oudeyer 2018 [T].** Cédric Colas, Olivier Sigaud, Pierre-Yves Oudeyer. "How Many Random
  Seeds? Statistical Power Analysis in Deep Reinforcement Learning Experiments." arXiv:1806.08295 (a
  preprint; no peer-reviewed venue verified). https://arxiv.org/abs/1806.08295. Checked.
  - It covers Welch's t-test (with the Welch-Satterthwaite df) and the bootstrap CI test.
  - The bootstrap test "should not be used with small sample sizes (< 10). Even in this case, the probability
    of type-I error (≈ 10%) is under-evaluated by the test (5%)". Message 4: "A bootstrap test should not be
    used with less than 20 samples."
  - Final recommendations: "Use the Welch's t-test over the bootstrap confidence interval test"; set
    α < 0.05; correct for multiple comparisons; "Use at least n = 20 samples in the pilot study"; use a
    larger N than power analysis prescribes.
  - Worked example: with N = 5, β = 0.51; N = 10 gives β = 0.19.
- **Colas, Sigaud, Oudeyer 2019 (added) [T].** "A Hitchhiker's Guide to Statistical Comparisons of
  Reinforcement Learning Algorithms." arXiv:1904.06979 (v2 2022, marked "Preprint").
  https://arxiv.org/abs/1904.06979. Checked.
  - "Using the t-test or the Welch's t-test with small sample sizes (<5) usually leads to high false
    positive rate".
  - It warns against "the bootstrap test (for N < 50)" and "the permutation test (for N < 10)".
  - Power 0.8 needs N ≈ 100 for a relative effect of 0.5, N ≈ 20 for 1, and N ≈ 5 to 10 for 2. "Small
    sample sizes like N = 5 would require 3 to 4 times larger effects."
- **Jordan et al. 2020 [T].** Scott M. Jordan, Yash Chandak, Daniel Cohen, Mengxue Zhang, Philip S. Thomas.
  "Evaluating the Performance of Reinforcement Learning Algorithms." *ICML 2020*, PMLR 119:4962-4973.
  arXiv:2006.16958. https://proceedings.mlr.press/v119/jordan20a.html. Checked.
  - Trials include hyperparameter selection ("complete" algorithms). The paper runs 10,000 trials per
    algorithm per environment.
  - "we recommend running between 1,000, and 10,000 samples, and using the PBP-t over bootstrap"; "one
    should be skeptical of results that use substantially fewer trials."
  - Table 2: bootstrap CI failure rates are 0.112 at 10 samples and 0.057 at 1,000, against a nominal 0.05.
    These rates are for their multi-environment aggregate procedure, not a two-sample test.
- **Patterson et al. 2024 [T].** Andrew Patterson, Samuel Neumann, Martha White, Adam White. "Empirical
  Design in Reinforcement Learning." *Journal of Machine Learning Research* 25(318):1-63, 2024.
  arXiv:2304.01315. https://jmlr.org/papers/v25/23-0183.html. Checked. JMLR is confirmed.
  - "It is clear that in almost all cases 5 runs is insufficient to make strong claims, but even 30 runs can
    be insufficient if the distribution is heavily skewed."
  - DQN on PuddleWorld: with 10 runs, CIs failed. "Approximately 20 runs were sufficient to accurately
    reflect the high variation and obtain accurate bootstrap confidence intervals, and 30 runs were
    sufficient to accurately estimate the average performance."
  - It recommends defaulting to bootstrap CIs and not reporting standard errors ("like a low-confidence
    confidence interval").
  - It recommends pairing (paired t-test, or a CI on the per-seed difference), because "pairing allows us
    to account for sources of variation due to the environment or initialization".
  - Seed selection ("best 5 seeds of 30") is called "bad practice".

## 7. Common random numbers [E, G]

- **Glasserman, Yao 1992.** Paul Glasserman, David D. Yao. "Some Guidelines and Guarantees for Common
  Random Numbers." *Management Science* 38(6):884-908, 1992. DOI 10.1287/mnsc.38.6.884. Checked (author
  PDF: https://business.columbia.edu/sites/default/files-efs/pubfiles/4261/glasserman_yao_guidelines.pdf).
  - "In its simplest form, CRN just requires that the systems under study be simulated with the same stream
    of random numbers." Var[f(X) - g(Y)] = Var[f(X)] + Var[g(Y)] - 2 Cov[f(X), g(Y)].
  - Synchronization (Section 2.3): "when CRN is used it should be implemented so that 'corresponding' random
    variables across simulations are generated from the same random numbers. This is the issue of
    synchronization."
  - Section 4.4: "In practice, this means keeping a separate stream {Ua(n), n > 0} of random numbers for each
    event a recommendation often encountered in the simulation literature."
  - Guarantees hold under monotonicity and continuity conditions. In a non-monotone example, "CRN may
    actually increase variance."
- **L'Ecuyer et al. 2002 (added).** Pierre L'Ecuyer, Richard Simard, E. Jack Chen, W. David Kelton. "An
  Object-Oriented Random-Number Package with Many Long Streams and Substreams." *Operations Research*
  50(6):1073-1075, 2002. DOI 10.1287/opre.50.6.1073.358. Checked. Streams are needed "to associate distinct
  'streams' of random numbers with different sources of randomness in the system to facilitate
  synchronization for variance reduction (Law and Kelton 2000)." This is the citable source for one stream
  per source of randomness.
- **Law and Kelton.** Averill M. Law, W. David Kelton. *Simulation Modeling and Analysis*, 3rd ed.,
  McGraw-Hill, 2000. The 4th (2007) and 5th (2015) editions are by Law alone. Bibliographic only: the book
  text was not available. The 4th-edition preface says "Chapter 11 gives a more detailed and practical
  discussion of how to implement the variance-reduction technique CRN in practice." Cite chapter and
  section only after checking a copy.

## 8. Random-effects meta-analysis, variance components, Satterthwaite [G]

- **DerSimonian, Laird 1986.** Rebecca DerSimonian, Nan Laird. "Meta-analysis in clinical trials."
  *Controlled Clinical Trials* 7(3):177-188, 1986. DOI 10.1016/0197-2456(86)90046-2. Bibliographic only.
  The estimator, as restated by IntHout et al. (below), is a method-of-moments estimate truncated at 0:
  τ² = max(0, (Q - (k - 1)) / (Σw_i - Σw_i²/Σw_i)), with normal-based CIs.
- **Hartung, Knapp 2001.** Joachim Hartung, Guido Knapp. "A refined method for the meta-analysis of
  controlled clinical trials with binary outcome." *Statistics in Medicine* 20(24):3875-3889, 2001.
  DOI 10.1002/sim.1009. Bibliographic only.
- **Sidik, Jonkman 2002.** Kurex Sidik, Jeffrey N. Jonkman. "A simple confidence interval for
  meta-analysis." *Statistics in Medicine* 21(21):3153-3159, 2002. DOI 10.1002/sim.1262. Bibliographic only.
- **IntHout, Ioannidis, Borm 2014 (behaviour with few studies).** Joanna IntHout, John P. A. Ioannidis,
  George F. Borm. "The Hartung-Knapp-Sidik-Jonkman method for random effects meta-analysis is
  straightforward and considerably outperforms the standard DerSimonian-Laird method." *BMC Medical Research
  Methodology* 14:25, 2014. DOI 10.1186/1471-2288-14-25. Checked (PMC4015721).
  - HKSJ CIs are "based on the t-distribution with the degrees of freedom equal to the number of trials minus
    one, and a weighted version of the DL standard error".
  - "When the significance level was 5%, the HKSJ error rates at most doubled, whereas for DL they could be
    over 30%."
  - "Even with the HKSJ method, extra caution is needed when there are =<5 studies of very unequal sizes."
- **Röver, Knapp, Friede 2015 (added).** Christian Röver, Guido Knapp, Tim Friede.
  "Hartung-Knapp-Sidik-Jonkman approach and its modification for random-effects meta-analysis with few
  studies." *BMC Medical Research Methodology* 15:99, 2015. DOI 10.1186/s12874-015-0091-1. Checked
  (abstract).
  - Standard HKSJ "works well when the treatment effect estimates to be combined are of comparable
    precision, but nominal error levels are exceeded when standard errors vary considerably between
    studies".
  - The modified version (mKH) is "recommended, especially when only a few studies contribute".
- **One-way random-effects ANOVA estimator.** Shayle R. Searle, George Casella, Charles E. McCulloch.
  *Variance Components*. Wiley, 1992. DOI 10.1002/9780470316856. Bibliographic only; the text was not
  checked.
  - For the balanced case, the standard moment estimator (MS_between - MS_within)/n can be negative.
  - Supporting checked source: C. S. Wang, B. S. Yandell, J. J. Rutledge. "The dilemma of negative analysis
    of variance estimators of intraclass correlation." *Theoretical and Applied Genetics* 85:79-88, 1992.
    DOI 10.1007/BF00223848. It says: "At least two common practices exist when a negative variance component
    estimate is obtained, either setting it to zero or not reporting the estimate". Truncated estimators
    have "some advantages over the ANOVA in terms of MSE. However, the large biases may make" them
    "objectionable" when the true value is small.
- **Satterthwaite 1946.** F. E. Satterthwaite. "An Approximate Distribution of Estimates of Variance
  Components." *Biometrics Bulletin* 2(6):110-114, 1946. DOI 10.2307/3002019. Bibliographic only.
- **Welch 1947 (companion).** B. L. Welch. "The generalization of 'Student's' problem when several different
  population variances are involved." *Biometrika* 34(1-2):28-35, 1947. DOI 10.1093/biomet/34.1-2.28.
  Bibliographic only.

## 9. Non-inferiority and equivalence [G]

- **Schuirmann 1987.** Donald J. Schuirmann. "A comparison of the Two One-Sided Tests Procedure and the
  Power Approach for assessing the equivalence of average bioavailability." *Journal of Pharmacokinetics and
  Biopharmaceutics* 15(6):657-680, 1987. DOI 10.1007/BF01068419. Checked (abstract). TOST "leads to the same
  conclusion as the approach ... based on the usual (shortest) 1-2α confidence interval for the true
  average difference", and has "uniformly superior properties to the power approach in most cases".
- **FDA 2016.** U.S. FDA (CDER/CBER). *Non-Inferiority Clinical Trials to Establish Effectiveness: Guidance
  for Industry*. November 2016. https://www.fda.gov/media/78504/download. Checked.
  - The test compares "the upper bound of the two-sided confidence interval for C-T with the NI margin, M,
    which is specified in advance".
  - The aim is to show that C-T "is less than some prespecified NI margin (M)". M1 is the whole control
    effect; M2 is "the largest clinically acceptable difference".
- **ICH E9 (1998).** *Statistical Principles for Clinical Trials*, Section 3.3.2.
  https://database.ich.org/sites/default/files/E9_Guideline.pdf. Checked.
  - "An equivalence margin should be specified in the protocol; this margin is the largest difference that
    can be judged as being clinically acceptable".
  - "Concluding equivalence or non-inferiority based on observing a non-significant test result of the null
    hypothesis that there is no difference ... is inappropriate."
  - ICH E10 was not checked.

## 10. Group sequential designs [G]

- **O'Brien, Fleming 1979.** Peter C. O'Brien, Thomas R. Fleming. "A Multiple Testing Procedure for
  Clinical Trials." *Biometrics* 35(3):549-556, 1979. DOI 10.2307/2530245. Checked (abstract, PubMed
  497341). "The overall size of the procedure is shown to be controlled with virtually the same accuracy as
  the single sample chi-square test ... The power is also found to be virtually the same."
- **Pocock 1977.** Stuart J. Pocock. "Group sequential methods in the design and analysis of clinical
  trials." *Biometrika* 64(2):191-199, 1977. DOI 10.1093/biomet/64.2.191. Bibliographic only. As described
  by Lan and DeMets: "an adjusted critical value, so that when standard significance tests are planned to be
  performed repeatedly for a fixed number of times, an overall significance level α will be achieved."
- **Lan, DeMets 1983.** K. K. Gordon Lan, David L. DeMets. "Discrete sequential boundaries for clinical
  trials." *Biometrika* 70(3):659-663, 1983. DOI 10.1093/biomet/70.3.659. Checked (JSTOR scan).
  - Summary: earlier "methods require that the total number of decision times be specified in advance". The
    boundary "is determined by α*(t), and by past and current decision times, but does not depend on the
    future decision times or the total number of decision times."
  - With an O'Brien-Fleming-like α*(t), "we have no need to specify either K or spacing between decision
    times in advance."
- **Jennison, Turnbull.** Christopher Jennison, Bruce W. Turnbull. *Group Sequential Methods with
  Applications to Clinical Trials*. Chapman and Hall/CRC, 2000 (Crossref date 15 Sep 1999). DOI
  10.1201/9780367805326. Bibliographic only. Crossref also lists a 2025 successor by the same authors, *Group
  Sequential and Adaptive Methods for Clinical Trials* (DOI 10.1201/9781584888482).

## 11. Multiple comparisons [G]

- **Benjamini, Hochberg 1995.** Yoav Benjamini, Yosef Hochberg. "Controlling the False Discovery Rate: A
  Practical and Powerful Approach to Multiple Testing." *Journal of the Royal Statistical Society Series B*
  57(1):289-300, 1995. DOI 10.1111/j.2517-6161.1995.tb02031.x. Abstract seen via search snippets only: "A
  simple sequential Bonferroni-type procedure is proved to control the false discovery rate for independent
  test statistics". Extensions to dependence (Benjamini and Yekutieli 2001) were not checked.
- **Holm 1979.** Sture Holm. "A Simple Sequentially Rejective Multiple Test Procedure." *Scandinavian
  Journal of Statistics* 6(2):65-70, 1979. JSTOR 4615733 (no DOI). https://www.jstor.org/stable/4615733.
  Bibliographic only. Secondary sources agree that it is a step-down procedure that controls the
  family-wise error rate for any combination of true hypotheses and is uniformly more powerful than
  Bonferroni.

## Citation corrections to carry into the design document

1. "Gibson et al. 2012 (NIPS)": authors are Gibson, Burch, Lanctot, Szafron, with no Bowling. If Bowling is
   listed, the citation is the AAAI 2012 paper. Both papers support "five runs, 95% CI error bars". Neither
   gives a numeric between-run variance.
2. AIVAT: cite AAAI-18 (five authors, pp. 949-956) for the 85% / 44x DeepStack figures. The arXiv 1612.06915
   version has four authors and reports "more than a factor of 10". The proceedings misspell Morrill as
   "Morill".
3. Bouthillier et al.: the venue is MLSys 2021 (Proceedings of Machine Learning and Systems 3), not the "3rd
   MLSys Conference 2020" printed in the arXiv header.
4. Patterson et al.: JMLR 25(318):1-63, 2024 (not 2023).
5. Colas et al. 2018 is an arXiv preprint. Its stronger statements about t tests with fewer than 5 seeds
   are in the 2019 follow-up (arXiv:1904.06979).
6. Not verified against full text: Law and Kelton (section numbers), Searle et al., Satterthwaite 1946,
   Pocock 1977, Jennison and Turnbull, Holm 1979, Hartung-Knapp 2001, Sidik-Jonkman 2002, DerSimonian-Laird
   1986 (content taken from IntHout 2014's restatement).
