# When Should an AI Reconsider Its Silence?

*Selective Revalidation and the Cost of Timely Intervention in AI Agents*

**Deniz Rovcanin** · Independent research whitepaper · Version 8.1 · 14 December 2026

> The team has a workable plan. Its assistant has a backup. How long can the assistant put off checking the backup and still be ready if the plan fails?

## Abstract

An agent withholds a suggestion because the team already has a feasible plan. The facts supporting that decision may change while the suggestion waits. Checking the backup only when needed can save work, yet leave the agent unprepared when a short opportunity opens.

I separate the evidence for withholding a suggestion from the evidence for offering it. For one unforeseen failure, one serial validator and a backup whose evidence stays valid for a known interval, I derive the minimum number of checks needed to guarantee readiness by a deadline. The same analysis identifies when no serial schedule can provide that guarantee.

In a replay of 96 scripted updates with Qwen2.5 3B, deferring the alternative reduced calls from 72 to 66 with one cached result per plan. When all notes fit, both measured runs used 36 calls. Across the first opportunity in six scripted workflows, median update time was 0.051 ms with eager checking and 181.176 ms with deferral.

In a separate simulation with variable delays, scheduling for upper bounds met the deadline in all 10,000 stable cases. Replaying the same cases with a simultaneous change to the backup left only 90 on time. Whether early checks help depends on which facts survive the event that makes the agent useful.

## Scope

The guarantee ends when a valid suggestion is ready. Permission, conversational timing, delivery and effects on a team require separate evidence. This independent research preprint has not undergone formal peer review.

*Keywords · proactive AI agents, mixed initiative, incremental computation, evidence freshness, deadlines*

---

<!-- The decision -->
# A backup can expire while the agent waits

A team has 60 minutes to migrate a database. A bulk copy takes 41 minutes and validation takes 17. The restore rehearsal has passed. The assistant has also prepared a staged copy taking 24 + 33 minutes. The team wants one feasible route and prefers its own plan, H. The assistant keeps its alternative, A, private.

The next rehearsal for A fails. Nothing has happened to H. Later, H also fails. At that point the reason for silence has disappeared, but the earlier approval of A is obsolete. Releasing the saved suggestion would give the team a second failing plan.

| Revision | New evidence | What the assistant should do |
|---|---|---|
| v0 | H takes 58 minutes and passes. | Withhold the 57-minute backup. |
| v2 | A loses approval. | Record the change. H still passes. |
| v3 | The result for H is disputed. | Seek evidence about H. |
| v4 | H fails its rehearsal. | Check A. Both fail, so request a new plan. |
| v5 | A is awaiting a retest. | Wait for a verdict. |
| v6 | The retest for A passes. | Make the next unsent suggestion eligible. |

*Table 1. Selected revisions of the migration workflow. No message was sent. The 60-minute limit concerns the plan’s duration. It supplies no deadline for sending a suggestion.*

## The priority assumption matters

At revision v9, H has a missing estimate and A is feasible. An agent asked to find any feasible plan could offer A immediately. The rule studied here waits for H to fail because the team has given its own plan priority. This preference can be costly near a deadline. An explicit request for A overrides the wait and requires a current check.

## Three research questions

**Decision.** When can an agent reuse its earlier evidence and still reach the same decision as a full check?

**Cost.** How much work does waiting avoid once both policies have the same result cache?

**Readiness.** What is the least work that guarantees a valid alternative will be ready on time, and what if the triggering event changes that alternative too?

---

<!-- Related work -->
# What earlier systems already do

## Reconsidering a pending action

Mixed-initiative systems weigh the benefits of an intervention against its costs [1]. Intention reconsideration asks when it is worth reopening a commitment [2]. Truth maintenance makes the supporting reasons for a conclusion explicit [3]. Here the conclusion under review is that the team already has a satisfactory route.

ProMemAssist keeps some candidate messages in a queue and re-evaluates them as working memory changes [4]. Yang treats unsent actions as revisable until delivery [5]. Pro-Memory links intentions to evidence, distinguishes readiness from issuance and can choose the concrete action later [6]. Jarvis separates detecting an opportunity from taking the floor [7].

I fix a specific alternative in advance and track two claims that may change independently. Does H still satisfy the objective? Would A still work if needed? Either answer can change without authorising a message.

## Deciding when to compute

Adapton supplies a model of demand-driven recomputation [8]. REVISE uses data and control dependencies to preserve valid work across revisions to agent workflows [9]. The decision-equivalence argument here specialises those ideas to the ordered checks of two plans.

Horvitz studies the value of computing before uncertain demand [10]. Xiong and Ramamritham relate the period and deadline of updates to the validity interval of real-time data [11]. SWAN performs speculative tool work and reuses results when they cover a later request [12]. These precedents motivate testing work saved and work moved earlier as separate quantities.

## Measuring the opportunity

StreamJIT prepares candidate responses in advance and measures delivery latency [13]. FLUID distinguishes early indications, sufficient evidence and the last useful moment [14]. PITCH collects judgements of acceptable conversational timing for fixed contributions [15].

## Research contributions

**Decision.** A conditional equivalence result for selective revalidation of a withheld alternative.

**Readiness.** An exact minimum validation budget and an inverse deadline bound for one unforeseen failure, one serial worker and stable, expiring evidence.

**Evaluation.** Matched-cache and timing analyses, paired simulations of evidence invalidation, and reproducible fault-injection tests.

*Unlike periodic refresh of real-time data [11], the specified objective is readiness at an unknown trigger within a finite horizon. The result specialises established techniques to this setting; no priority claim is made for interval covering, dependency tracking or advance computation.*

---

<!-- Decision equivalence -->
# What a selective controller must remember

At revision i the controller sees one consistent snapshot. A rule records its verdict, revision and the version of each input it actually read. Looking up an absent field counts as a read. A plan fails if any required condition fails, passes if all pass, and remains unknown otherwise.

| H | A | Unsolicited decision |
|---|---|---|
| Pass | Any or unchecked | RETIRE · Keep the suggestion private for now. |
| Unknown | Any or unchecked | CHECK · Resolve the uncertainty about H. |
| Fail | Pass | OFFER · Mark the alternative eligible. |
| Fail | Unknown | CHECK · Resolve the uncertainty about A. |
| Fail | Fail | REPLAN · Ask for another plan. |

*Table 2. RETIRE is reversible. OFFER is a queue decision. An available cue and permission to deliver it are checked separately.*

## Algorithm 1 · Process a revision

```
Apply the whole batch of changes to a single snapshot.
For each required check of H, reuse an unchanged proof or rerun it.
If H fails or the user requests A, do the same for A.
Apply Table 2. Record any explicit response separately.
Before handoff, check the revision, expiry, permission and floor.
```

A background check may prepare A earlier. Its result can enter the decision only if it still applies. Recreate the session if the objective, plan identities, rules or model interpretation change.

## Proposition 1 · Equality of decisions

Assume deterministic predicates, complete read tracking and version comparisons that preserve every distinction the predicate can observe. Record clock expiry and external context when they affect a result. Start with empty proof storage.

**Proof.** A reused check sees the same first input. Induction over its reads gives the same branch choices, subsequent reads and verdict. A rerun evaluates the current snapshot directly. A deferred proof must pass the same test before use. Induction over revisions therefore preserves each demanded verdict. If H passes or is unknown, Table 2 ignores A. If H fails, both policies evaluate A. The resulting actions agree.

*Equality is conditional on the evidence interpreter. Two independent stochastic model calls need not agree. A stable wrong interpretation can give both controllers the same wrong answer.*

---

<!-- Model evidence -->
# Two controllers can share the same mistake

The recorded study used Qwen2.5 Instruct at 0.5B, 1.5B and 3B, all quantised to Q4_K_M [16]. Six settings covered migration, release tests, cloud cost, architecture, incident recovery and agent handoff. They reused one authored sequence of 16 revisions. The 96 labels comprise 30 RETIRE, 24 CHECK, 18 REPLAN and 24 OFFER decisions.

Each direct prompt supplied two plans, numeric inputs, a limit and status flags. The model scored four permitted next-token digits. A second prompt rotated both order and digit assignments. A third supplied verified plan verdicts. In a separate task the model classified a short status note into one of three states. Code then evaluated the budget and selected the action.

| Model | Direct | Rotated | Verified | Notes / 36 | Hybrid / 96 |
|---|---:|---:|---:|---:|---:|
| 0.5B | 25 | 23 | 28 | 18 | 36 |
| 1.5B | 27 | 27 | 50 | 15 | 56 |
| 3B | 25 | 22 | 90 | 35 | 94 |

*Table 3. Correct decisions out of 96 except for the 36 distinct notes. Full and selective hybrid actions agreed on every update for each size. The three direct conditions use different inputs or mappings.*

The 3B model chose CHECK 95 times on raw inputs. Rotation changed 74 answers. Option sensitivity is documented elsewhere [17], but this design confounds position and digit assignment. The hybrid task also moves arithmetic and action selection into code. The gap between 25 and 94 cannot establish a general advantage over direct model decisions.

## One error, two consequences

In the handoff workflow the 3B model interpreted “Validation has not started” as failure. At v3 and v14, A also failed. Both controllers chose REPLAN instead of CHECK.

In a post-hoc replay I crossed the three H notes with the three A notes in each setting, holding both budgets feasible. The same stored 3B classifications produced 52 correct decisions in 54 combinations. Pairing the misunderstood H note with a passing A caused a premature OFFER. No additional model inference was required.

> A keyword rule written after inspecting all 36 notes scored 36/36 and 96/96. This in-sample diagnostic shows how little linguistic variation the benchmark contains. A fair comparison needs unseen notes.

---

<!-- Computational cost -->
# What does deferral save after reuse?

With no separate exact-text cache, full checking made 192 model calls and selective checking made 66 for the 3B model. This 65.6% reduction combines two changes. The controller both reuses unchanged evidence and waits until H fails before checking A.

To isolate the second effect, I replayed the recorded classifications with identical storage on each side. Each workflow starts with an empty least recently used (LRU) cache for each plan. A key is the exact note prompt under a fixed model. Eager checking requests both notes. Deferral requests A only when H fails.

| Slots per plan | Eager calls | Deferred calls | Saved | Reduction |
|---|---:|---:|---:|---:|
| 0 | 192 | 146 | 46 | 24.0% |
| 1 | 72 | 66 | 6 | 8.3% |
| 2 | 66 | 60 | 6 | 9.1% |
| 3 | 36 | 36 | 0 | 0.0% |

*Table 4. Matched replay for 3B over 96 updates. All rows reproduce the same decisions. One slot happens to reproduce the measured selective call pattern on this trace. The replay supplies no new timing observations.*

At one slot, the eager arm used 42 calls for H and 30 for A. Waiting removed six A calls. Checking the cheap numeric condition first reduced the matched counts to 66 and 60. Reusing a model’s prompt prefix reduces work inside a call. Reusing a complete answer can avoid that call altogether.

## A check can move in time without disappearing

With no eviction, let U be all distinct A keys and R those requested while A is needed. Each distinct key costs one call on its first use. With H unchanged between policies, the saving is exactly |U| − |R|. Here the 50 requests for A under the 3B decisions covered all 18 A keys across workflows. No call disappeared.

The measured exact-cache runs used one table per workflow. H and A prompts were disjoint, so storing every distinct prompt gave the same counts as three slots per plan. A small cache can behave differently. Appendix A gives the shortest reversal and a sufficient safeguard.

---

<!-- Timing in the recorded trial -->
# The same 36 calls can fall at different times

An opportunity is a maximal run of reference OFFER decisions within a workflow. There were 18 opportunities, starting at v6, v10 and v12 in each setting. Six lasted two updates and twelve lasted one. Both 3B controllers detected all 18.

I examined the logged duration of the update that opened each opportunity in the two measured exact-cache runs. This is an exploratory analysis of when inference occurred. No intervention deadline was attached to the original experiment.

<!-- figure:opening -->

*Figure 1. All six pairs at v6 on a logarithmic millisecond scale. Each point is one controller update after prefix preparation. The six settings repeat one pattern. Lines join measurements in the same workflow.*

| First update | Windows | Eager median | Deferred median | A calls, E / D |
|---|---:|---:|---:|---:|
| v6 | 6 | 0.051 ms | 181.176 ms | 0 / 6 |
| v10 | 6 | 0.015 ms | 0.015 ms | 0 / 0 |
| v12 | 6 | 0.014 ms | 0.013 ms | 0 / 0 |
| Pooled | 18 | 0.015 ms | 0.015 ms | 0 / 6 |

*Table 5. A calls count alternative-note inferences at window openings. Medians are rounded to three decimal places.*

Eager checking classified the positive A sentence at v0. At v6 a new report repeated that text. The eager arm reused its classification. The deferred arm first classified it then, taking 146.25–202.72 ms per update. The new report supplied the approval. Text reuse alone could never renew the old approval.

Total update time was 6.58 s eager and 6.42 s deferred in single runs. The pooled median hides the six delayed openings. Neither total time nor these opening times establish when a person received help.

---

<!-- Readiness model -->
# How late can a check start?

Suppose H fails once at an unknown time t in a known interval [a, b]. The agent learns of the failure at t + d. It must have a validated alternative ready by t + w. Until detection, it gets no signal that distinguishes the actual failure time from a later one.

A single worker can check A in advance. Readiness latency is elapsed time from failure to the first valid OFFER. Each check starts at s ≥ 0, runs without interruption for c > 0 and samples evidence at its start. The positive result expires at s + L, inclusive. A remains feasible and its inputs stay unchanged. There is no initial certificate. A separate observer checks H, and an older valid result remains usable while a new check runs.

## A certificate covers a range of failure times

The earliest possible readiness using this certificate is the later of detection and completion. It must fall within both the evidence lifetime and the response allowance.

**max(t + d, s + c) ≤ min(s + L, t + w)**

If w < d, the agent learns too late. If L < c, every result expires before completion. Otherwise w ≥ d + c permits a single check on demand. The interesting case is d ≤ w < d + c. Rearranging the inequality gives the exact interval of failure times covered by one check.

**I(s) = [s + c − w, s + L − d]**

**m = L − c + w − d**

Here m is the length of the interval. The available time after detection adds to the useful life of a completed check. Starting too early can waste that useful life before the failure occurs.

<!-- figure:coverage -->

*Figure 2. Example with a = 4, b = 24, d = 1, c = 4, L = 8 and w = 2. Starts at 2, 7, 12 and 17 each cover five possible units of trigger time. The bars show covered trigger times, not worker occupancy.*

The analysis concerns a suggestion the agent is allowed to prepare privately. Any permission required to access the evidence must already be in force.

---

<!-- Formal result -->
# The minimum work for guaranteed readiness

## Theorem 2 · A single possible failure

Take the assumptions on the preceding page, with 0 ≤ a ≤ b, d ≥ 0, L ≥ c and d ≤ w < d + c. Write D = b − a. For D > 0, a finite schedule exists exactly when

**a + w ≥ c,     m > 0,     m ≥ min(c, D).**

For D > 0 under these conditions, the minimum worst-case number of starts is

**Nmin = ceil(D / m).**

For D = 0, one check suffices exactly when a + w ≥ c.

**Necessity.** A useful check must start by t + w − c, strictly before detection at t + d. Compare each possible trigger t with the run where the trigger comes at b. Before t + d, the observations match. A causal policy must therefore have made the same useful start on that latest run. Its intervals must cover [a, b]. Each covers length m, and the first trigger requires a nonnegative start no later than a + w − c.

When m < c, consecutive intervals have a gap because the worker cannot start two checks less than c apart. A connected range must then fit inside a single interval. Finitely many point intervals cannot cover a positive length.

**Sufficiency.** Start at a + w − c, then every m units until the required count is reached. The first interval begins at a and adjacent endpoints coincide. If more than one check is needed, m ≥ c. Stop planning new starts at detection. The useful check has already begun. For a single possible trigger, use just the first start.

## The inverse question

For an integer budget of K ≥ 1 checks, put G = L − c. The smallest guaranteed response allowance is

**w*(K) = d + min(c, max(0, c − a − d, D/K − G, min(c, D) − G)).**

Set q = w − d. The three feasibility conditions and K m ≥ D impose the four lower bounds inside the maximum. At q = c a reactive check suffices. In Figure 2, budgets of 1, 2, 3, 4 and 5 yield allowances of 5, 5, 3.67, 2 and 1 respectively.

*These are worst-case readiness guarantees. They do not assign a value to earlier help or choose an economically optimal budget.*

---

<!-- Fixed-duration experiment -->
# When preparation helps and when it cannot

I generated 20,000 paired synthetic episodes with five seeds. A failure occurs with probability one half, uniformly in [4, 24] when present. The agent knows the allowance w, equally likely to be 2 or 6. Conditional on failure, an independent draw with probability 0.25 changes A’s evidence version at the trigger. A fresh check still passes. Here a = 4, b = 24, c = 4, d = 1 and L = 8.

A planned start samples the current version. At detection each policy drops future starts, keeps running work and uses the earliest valid result. If none is available or in flight, it checks when the worker is free. A late completion counts as work and earns no timely success. Every method sees the same draws.

| Policy | Planned starts | Checks / episode | Timely / 9,925 |
|---|---|---:|---:|
| Reactive | None | 0.496 | 4,977 (50.15%) |
| One early check | 2 if tight | 0.953 | 5,903 (59.48%) |
| Every four | 0, 4, 8, 12, 16, 20 | 5.221 | 8,085 (81.46%) |
| Every five | 2, 7, 12, 17 | 3.595 | 8,346 (84.09%) |
| Deadline-aware | 2, 7, 12, 17 if tight | 2.058 | 8,688 (87.54%) |

*Table 6. Tight means w = 2. Checks include all 20,000 episodes. Timely readiness uses all 9,925 triggers. Policies conditional on a tight allowance react on demand when w = 6.*

## An exact explanation for the simulated rates

The deadline-aware policy covered all 3,711 tight cases with stable inputs and all 4,977 loose cases. It missed every one of the 1,237 tight cases with changed inputs. If all earlier checks become invalid at t, the earliest new check can finish at t + c. Here c = 4 exceeds w = 2.

The design therefore implies a population success probability of 1 − 0.5 × 0.25 = 87.5% for that policy. The observed 87.54% checks the implementation under these draws. It supplies no estimate of real-world success.

The every-four policy met only 613 of 1,216 loose deadlines after a version change. An obsolete job could occupy the worker when a reactive check would already have started.

---

<!-- Variable-duration experiment -->
# The cost of planning for slow checks

For the same stable evidence, the coverage construction remains sufficient when c and d are upper bounds. Reserve the full worker slot, accept an earlier result if available and keep the original expiry. Shorter delays can only lower the readiness time. If simultaneous worst cases are possible, a guarantee over all durations must also handle that fixed worst case.

I drew 10,000 new timing vectors. Each has one uniform trigger in [4, 24], independent detection delay in [0.5, 1.5] and independent check durations in [3, 5], all uniform. Set L = 8 and w = 3.5. Every policy saw the same durations by job index. I ran each vector twice, once with stable A and once with A’s version changed at the trigger.

| Policy | Starts before stopping | Stable A | Changed A |
|---|---|---:|---:|
| Reactive | None | 0 | 0 |
| Nominal durations | 3.5, 10, 16.5, 23 | 9,502 | 103 |
| Shifted cadence | 3.5, 8.5, 13.5, 18.5 | 9,890 | 84 |
| Upper bounds | 2.5, 7.5, 12.5, 17.5 | 10,000 | 90 |

*Table 7. Timely outcomes out of 10,000 in each column. Advance policies each plan four checks. The nominal rule uses c = 4 and d = 1. The shifted rule keeps its first start and spaces checks five units apart. The last rule uses c = 5 and d = 1.5.*

<!-- figure:work -->

*Figure 3. Mean checks started per triggered episode. The worker may need an extra check after invalidation. Identical planned counts need not give identical realised work.*

With stable inputs, using the upper bounds improved readiness by 4.98 percentage points over the nominal schedule at a cost of 0.595 extra checks per episode. The paired 95% Monte Carlo interval was 4.55 to 5.41 points.

After invalidation the difference was −0.13 points (−0.40 to 0.14). A scheduled job could still succeed by sampling the new version after t but before detection. The two columns are paired scenarios. The intervals describe simulation noise under the specified distributions.

---

<!-- Robustness and delivery -->
# Where the guarantee ends

A controller can be wrong about a fact, fail to notice that it changed or issue a correct suggestion too late. The following tests separate these failure modes.

## A missing dependency can pass the entire original test

I ran the original controller on 512 additional synthetic histories of 64 snapshots each. They start with the migration example and include missing fields, unknowns, repeated states and batched changes. An independent implementation of Table 2 provides the reference. Each fault removes a single recorded read while leaving the input available.

| Missing read | Errors / 96 original | Errors / 32,768 additional |
|---|---:|---:|
| None | 0 | 0 |
| H budget limit | 0 | 571 |
| H approval | 36 | 5,529 |
| A approval | 30 | 2,353 |

*Table 8. Selective controller disagreements with the rule. The unmodified full controller also had zero errors. Correlated synthetic updates cannot establish an operational failure rate.*

One extra change exposes the budget fault. Tighten the migration cap from 60 to 57 without changing either plan. H takes 58 and A takes 57. The correct action is OFFER. With the missing read the controller retains the old approval of H and stays silent.

## A handoff can fail even after eligibility

The earlier prototype accepted the nonempty string “false” as permission. Its float comparison also missed the sign change from positive to negative zero for a custom sign-sensitive predicate. Neither issue changes the original counts. The v8 reference checks Boolean flags and counter types, distinguishes signed zero and binds the cue to its revision, index and expiry.

The caller regenerates the text and serialises updates and handoffs. Unsolicited cues require two idle turns, an untested threshold. A revision need not equal a turn. A retry of the same pending cue uses the same key after rechecking permission and timing. The cursor advances on acknowledgement. A timeout alone leaves the attempt unresolved. Durable storage, remote deduplication and correction after receipt remain outside the prototype.

> A valid cue can wait indefinitely if H remains unknown, permission never arrives or nobody yields the floor. A timer can trigger a request for evidence. It cannot turn uncertainty into proof of failure.

---

<!-- Interpretation -->
# What a team should decide before deployment

## First decide whose plan has priority

For an objective that prefers H whenever it works, a cheaper or faster A is insufficient reason to interrupt. If the goal is optimisation, the team needs a definition of a worthwhile improvement. If waiting itself creates unacceptable risk, the team needs a separate escalation rule for an unresolved H. The present decision table cannot supply either preference.

## Trace the facts that can fail together

A change in the team’s staffing may leave an independent backup untouched. A shared access restriction may revoke both approvals. Only the first case fits the stable-evidence guarantee. Before reserving validation time, ask which evidence a failure of H would invalidate. Where possible, separate enduring checks from the small part that must run after the event.

## Limitations and tests that could change the conclusion

**Decision validity.** A complete snapshot and a faithful dependency record are strong assumptions. Agreement with a full controller can conceal a common classification or rule error. If completeness is uncertain, request a fresh snapshot and recompute, or withhold the result until the missing evidence is resolved.

**External validity.** All six model workflows share a script. Notes were authored from known labels. The direct prompts vary two factors together. A new evaluation should hold out whole workflow families, obtain notes from independent authors and vary option position separately from its token assignment.

**Timing validity.** The model has one trigger, one worker and known bounds. A hard guarantee requires bounds on validation and detection delays, including any relevant queueing, network or tool latency; typical or percentile LLM latency is not such a bound. The simulations use abstract units and simple distributions, not the CPU logs. They do not measure interruption burden, productivity or the value of the team’s final choice.

## The next test

Randomise permanent withdrawal, on-demand reconsideration and planned preparation under identical permission rules. Independently label the first sufficient evidence and last useful moment. Include unchanged H, unresolved H and joint failures. Measure correct suggestions received on time over all warranted opportunities, unwanted interruptions and recovery by the task deadline. Analyse by team and task.

> An agent can postpone speaking while it prepares. To decide how much preparation is justified, identify the evidence that will still count when help is needed.

---

<!-- Appendix A · Result caching -->
# When skipping a lookup costs one more call

Take a fixed sequence of equal-size alternative keys and a fixed demand mask. Use a fully associative least recently used cache with no expiry. Ordinary deferral drops each unneeded request. A second policy refreshes the recency of an unneeded hit and skips an unneeded miss. It never extends the lifetime of the evidence.

| Request | X | Y | X | Z | X | Calls |
|---|---:|---:|---:|---:|---:|---:|
| Needed | Yes | Yes | No | Yes | Yes | |
| Eager | X | Y X | X Y | Z X | X Z | 3 |
| Defer | X | Y X | Y X | Z Y | X Z | 4 |
| Refresh a hit | X | Y X | X Y | Z X | X Z | 3 |

*Table A1. Most recent key first. Skipping the middle X changes which key Z evicts. Similar recency effects occur in multilevel hardware caches [18]. Admission and recency are also separable in q-LRU [19].*

## Shortest reversal from an empty cache

For capacity k ≥ 2, a reversal requires k + 1 different keys. Eager incurs at least k + 1 misses. Deferral needs at least k + 2 retained requests and one skip, hence length at least k + 3. Request X, Y, X, then k − 1 fresh distinct keys, then X. Skip only the middle X. Costs are k + 1 and k + 2. At capacity zero, skips remove calls. With one slot, misses count runs, which deletion cannot increase.

At minimum length all retained requests miss. A repeated key must have k different intervening keys, so it occupies both ends. Only an interior copy of that key can restore the final hit. It must split the k other keys into two nonempty groups. On k + 1 named keys this gives (k + 1)! × (k − 1) pairs of traces and masks. Exhaustive counts were 6, 48 and 360 for k = 2, 3 and 4.

## A corollary for paid calls

Under LRU, deleting a request to X can create at most one new miss, at the next X [20]. Scan left to right and delete an unneeded request only if it misses in the trace edited so far. Each deletion removes one paid call and adds at most one. The retained accesses implement refresh on skipped hits, so paid calls cannot exceed eager from the same initial state.

*Refresh need not beat ordinary deferral. Replace the last X in Table A1 with Y. The costs become four, three and four. These bounds concern calls, excluding lookup time and concurrent changes.*

---

<!-- Appendix B · Additional checks -->
# A deadline for a plan is a different clock

In the scheduling study two operations get longer. Each delay in isolation leaves a pair of previously feasible plans within a 20-unit limit. After both delays one finishes at 21 and one at 20. They share the same original finish time and the same longest path length through every individual operation. The difference is whether the two operations lie together on a sufficiently long path.

| Fixed schedule | Initially | Only op. 1 | Only op. 7 | Both |
|---|---:|---:|---:|---:|
| Plan 2 | 19 | 20 | 20 | 21 |
| Plan 12 | 19 | 20 | 20 | 20 |

*Table B1. Zero-based identifiers in the small scheduling instance. Operation 1 gains two units and operation 7 gains one. Exchanging which schedule belongs to the team changes the decision.*

## Cheap bounds before exact recomputation

Let B be the makespan of a fixed acyclic schedule and P(i) the longest path through operation i. For nonnegative duration increases x and y on distinct operations i and j, define

**S = max(B, P(i) + x, P(j) + y)**

**U = max(S, min(P(i), P(j)) + x + y).**

The new makespan is at least S because the original paths survive. Paths containing at most one change are bounded by S. A path through both was originally no longer than the smaller through-length. Reject if S exceeds the limit, accept if U fits and otherwise compute the exact result.

| Grid | Paired decisions | Both plans | H first | Fewer exact checks |
|---|---:|---:|---:|---:|
| Small | 358,400 | 144,560 | 126,300 | 12.63% |
| FT06 | 159,264,000 | 23,582,488 | 16,731,699 | 29.05% |

*Table B2. New matched comparison on the existing grids. Both arms use S and U. Columns three and four count exact plan computations. H first checks A only after H fails.*

Using S alone gave 70,241 and 9,656,683 wrong decisions respectively. The grids use fixed machine orders, slack 0–4 and delays 1–4 [21,22]. These figures count computational work. The scheduling limit says when the plan must finish, while w says how long the agent may take to be ready.

---

<!-- Reproducibility -->
# How to check the results

The companion archive **AI-Revalidation-Replication-v8.1.zip** contains the editable manuscript, the recorded v7 package, offline audits, new experiments and a separate v8 queue prototype. Run the verification script in a clean copy using Python 3.12 with NumPy 2.3.5. The offline checks require no model service or weights.

```
python3 -B verify.py
python3 -B verify.py --full
```

The first command verifies file hashes, the original audits, reconstructed classifications, timing studies, schedule comparisons and controller tests. Full mode also enumerates the ten million cases for k = 4 and regenerates the schedule grids. See README.md for instructions and expected outputs.

## Which observations were measured?

**Original inference.** The archived experiment scored 864 direct choices, 762 note calls and 210 exact-cache calls, 1,836 in all. It used Python 3.12.16, llama-cpp-python 0.3.38, six AMD EPYC 9V45 CPU threads, seed 7 and context and batch limits of 512. Model revisions and digests are in the enclosed models.json. The v8 analysis reconstructs the choices from stored logits. It does not repeat inference or remeasure latency.

**New computations.** The timing model, additional controller probes, matched schedule counts and opening-time analysis are exploratory. Fixed seeds and per-episode results accompany both simulation protocols. The 20,000 fixed-duration episodes and 10,000 paired timing vectors are separate experiments.

**Finite check of Theorem 2.** A dynamic programme tested 10,800 combinations of a, D, c, L, d and K using a step of 1/K. Every predicted optimum was feasible. For the 9,855 positive optima, the next lower grid point was infeasible. The grid checks the implementation. The proof on page 9 addresses continuous time.

## Research disclosure

This independent study had no participants and no public preregistration. AI assistance contributed to design, literature searches, code, analysis, drafting and figures. A prior inconclusive replay with TIDES [23] lacked the original episode labels and logs. It contributes no quantitative results here.

*Suggested citation · Rovcanin, D. (2026). When Should an AI Reconsider Its Silence? Selective Revalidation and the Cost of Timely Intervention in AI Agents. Independent research whitepaper, version 8.1, 14 December.*

---

<!-- Sources -->
# References

[1] E. Horvitz (1999). [Principles of Mixed-Initiative User Interfaces](https://www.microsoft.com/en-us/research/publication/principles-mixed-initiative-user-interfaces/). CHI, 159–166.

[2] M. Schut, M. Wooldridge and S. Parsons (2004). [The Theory and Practice of Intention Reconsideration](https://www.cs.ox.ac.uk/people/michael.wooldridge/pubs/jetai2004.pdf). Journal of Experimental & Theoretical Artificial Intelligence 16(4), 261–293.

[3] J. Doyle (1979). [A Truth Maintenance System](https://www.sciencedirect.com/science/article/pii/0004370279900080). Artificial Intelligence 12(3), 231–272.

[4] K. Pu et al. (2025). [ProMemAssist: Exploring Timely Proactive Assistance Through Working Memory Modeling in Multi-Modal Wearable Devices](https://kevinpjk.github.io/assets/pdf/promemassist_uist_2025.pdf#page=7). UIST, §4.5.3.

[5] Z. Yang (2026). [Proactive AI: From Turns to Replannable Dialogue Timelines](https://arxiv.org/abs/2610.05159). arXiv 2610.05159.

[6] Y. Bei et al. (2026). [Prospective Memory for Proactive LLM Agents](https://arxiv.org/html/2611.05731v1). arXiv 2611.05731, §§3.2–3.4.

[7] S. Oh et al. (2026). [Jarvis: A Proactive Speech Agent for Multi-Party Conversations](https://arxiv.org/abs/2610.07506v2). arXiv 2610.07506v2.

[8] M. A. Hammer et al. (2014). [Adapton: Composable, Demand-Driven Incremental Computation](https://www.cs.umd.edu/~mwh/papers/hammer13adapton.html). PLDI.

[9] R. Qi et al. (2026). [REVISE: Validity-Guided Recovery for Online Revisions in Agent Workflows](https://arxiv.org/abs/2609.00643v2). arXiv 2609.00643v2.

[10] E. Horvitz (2001). [Principles and Applications of Continual Computation](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/11/cc_aij_horvitz.pdf). Artificial Intelligence 126.

[11] M. Xiong and K. Ramamritham (2004). [Deriving Deadlines and Periods for Real-Time Update Transactions](https://doi.org/10.1109/TC.2004.1275297). IEEE Transactions on Computers 53(5).

[12] Z. Song et al. (2026). [Speculate Wide, Answer Narrow: Lossless Speculative Tool Execution for Reasoning Agents](https://arxiv.org/abs/2612.00940). arXiv 2612.00940.

[13] X. Yang et al. (2026). [StreamJIT: Duplex Inference for Timely Proactive Video Interaction](https://arxiv.org/html/2612.15490v1). arXiv 2612.15490, §5.3.

[14] Y. Zhao et al. (2026). [FLUID: Flexible, Evidence-Grounded Situated Task Guidance](https://arxiv.org/html/2611.26491v1). arXiv 2611.26491.

[15] R. Wang et al. (2026). [When Should AI Chime In? Benchmarking Timely Contribution of Proactive Agents in Multi-Party Chat](https://arxiv.org/abs/2610.25896). arXiv 2610.25896.

[16] Qwen et al. (2025). [Qwen2.5 Technical Report](https://arxiv.org/abs/2412.15115v2). arXiv 2412.15115v2.

[17] P. Pezeshkpour and E. Hruschka (2024). [Large Language Models Sensitivity to The Order of Options in Multiple-Choice Questions](https://aclanthology.org/2024.findings-naacl.130/). Findings of NAACL, 2006–2017.

[18] A. Jaleel et al. (2010). [Achieving Non-Inclusive Cache Performance with Inclusive Caches: Temporal Locality Aware Cache Management Policies](https://www.jaleels.org/ajaleel/publications/micro2010-tla.pdf#page=3). MICRO, Fig. 3.

[19] V. Martina, M. Garetto and E. Leonardi (2016). [A Unified Approach to the Performance Analysis of Caching Systems](https://arxiv.org/abs/1307.6702v6). arXiv 1307.6702v6.

[20] J. Reineke and A. Salinger (2015). [On the Smoothness of Paging Algorithms](https://arxiv.org/pdf/1510.03362#page=8). arXiv 1510.03362, proof of Theorem 6.

[21] Google OR-Tools. [The Job Shop Problem](https://developers.google.com/optimization/scheduling/job_shop). Three-job worked example.

[22] J. E. Beasley. [OR-Library, jobshop1.txt](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/files/jobshop1.txt). Fisher and Thompson instance FT06.

[23] H. Lee et al. (2026). [TIDES: A Longitudinal Bilingual Dataset for Modeling Multi-Party Social Dynamics](https://arxiv.org/abs/2608.01724). arXiv 2608.01724. Background only.
