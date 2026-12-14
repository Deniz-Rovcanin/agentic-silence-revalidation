# Technical supplement to version 8

The deadline statements and the classification of shortest traces are extensions to version 7. Neither is a priority claim. The assumptions matter more than the names of the policies.

## 1. When a recorded reason can be reused

At revision i let X_i be one complete, consistent snapshot. A predicate has a fixed interpretation and returns PASS, FAIL or UNKNOWN. Its proof stores its verdict, revision and every read including tests of absence. Reads of time, expiry, access context, model version, policy, plan identity, collections, order and negative queries must be versioned if they can affect the result. Otherwise invalidate the proof or start a new session. Equality of tracked values must imply indistinguishability to that predicate. For instance, treating floating point positive and negative zero as equal is sound for many arithmetic predicates but unsound if the predicate can inspect the sign. All proofs are local to the same objective and rule set.

Write H and A for the conjunctions of their current predicate results. Any known failure decides FAIL. An all-pass nonempty list passes. The remaining cases are UNKNOWN. For an unsolicited suggestion with an unconsumed candidate and a fixed priority for H, the rule for opening the queue is

    eligible_i  iff  H_i = FAIL and A_i = PASS.

A previous PASS proof for H is a reason for holding the alternative back. The proof going stale creates a duty to reconsider H, without implying H has failed. UNKNOWN leaves the decision open. A changed A proof alone need not force immediate work on A. Being ready by a deadline can nevertheless require early work. Queue state, a valid candidate, a live permission, access to the conversational floor and the decision to dispatch are separate predicates.

**Equivalence.** Start with empty proof storage. At revision i, for every demanded predicate either recompute it on X_i or reuse a prior proof whose complete read set is unchanged. With a deterministic computation, an identical first read yields the same next operation. Induction over reads yields the same branch, read set and verdict, even for dynamically selected dependencies. Consequently the stored verdict equals a fresh verdict at i. A skipped predicate is not certified at i and must still be checked when demanded. Induction over revisions maintains this invariant. If H passes or is unknown, the unsolicited action ignores A. If H fails, both policies demand A. Thus all four actions agree with a full check. Explicit queries, new objectives and the content of messages require their own rules. Two executions of a stochastic model need not agree. A fixed table of outputs gives a conditional replay guarantee.

**Safety and progress.** A sound queue decision does not ensure that the text is still valid at handoff. Recheck evidence and authority in the same serialized step as the local handoff. If the transport is asynchronous, define the commitment point, ownership of retries, idempotency key, acknowledgement, cancellation and correction. The v8 local prototype adds a pending handoff with an acknowledgement key. It still depends on truthful inputs and a caller that serialises updates with handoffs. If H never leaves UNKNOWN, the rule may wait forever. A timer can require a new assessment or a clarification, but a timer alone cannot turn UNKNOWN into FAIL. Permission that never arrives precludes unconditional delivery liveness.

## 2. A sharp cost and readiness boundary for one unforeseen trigger

A single H failure occurs at time t in [a,b], with 0 ≤ a ≤ b. The controller observes it at t+d, d ≥ 0, and cannot distinguish any later trigger before that observation. There is no initial certificate or prehistory. A is feasible, remains unchanged, and can be checked in advance without permission to issue it. Every validation starts at s ≥ 0 on one nonpreemptive server, takes a fixed c > 0, and yields a positive proof valid through s+L inclusive. Older valid proofs can be used while a new check runs. The H observer is separate. No contention, other triggers, revocations, failed calls or extra dispatch latency. The target is readiness by t+w for every t. Cost is the worst-case number of validations started. Work can stop being scheduled when the trigger is observed. A running job may finish.

For a certificate to be useful, the following condition is necessary and sufficient.

    max(t+d, s+c) ≤ min(s+L, t+w).

For w < d or L < c there is no solution under this model. For w ≥ d+c and L ≥ c, wait until detection and start one check. This is optimal for a triggered run and costs nothing if the trigger never comes.

For d ≤ w < d+c and L ≥ c the four pairwise inequalities above yield the closed trigger interval

    I(s) = [s+c−w, s+L−d],       m = |I(s)| = L−c+w−d.

Put D=b−a. The first trigger cannot be covered if a+w < c. When a+w ≥ c and D=0 one check suffices, starting at a+w−c. For D>0 the remaining necessary and sufficient conditions are m>0 and m ≥ min(c,D). The minimum is ceil(D/m).

**Necessity.** Any useful job must start by t+w−c < t+d. Compare each possible t to the path with the latest trigger b. Before detection at t+d these two paths have identical observations, so that same start must be present on the latest path. Its validation intervals must therefore cover [a,b]. Each covers length m. Single-server starts are separated by at least c. If m<c, consecutive coverage intervals have a gap and one interval must cover all D. If m=0 finitely many point intervals cannot cover D>0.

**Sufficiency.** Begin at s_1=a+w−c and space starts by m until reaching ceil(D/m) jobs. The first interval starts at a and adjacent endpoints coincide. Whenever more than one job is needed the spacing is at least c. On detection keep the useful result or current work and drop any later starts. No needed job starts at or after detection. This proves the count for a worst-case guarantee, not an optimum in expected utility.

**Dual form.** With L ≥ c, integer budget K ≥ 1 and G=L−c the smallest guaranteed elapsed time from trigger to readiness is

    w*(K) = d + min(c, max(0, c−a−d, D/K−G, min(c,D)−G)).

Set q=w−d. In the proactive regime the constraints are q ≥ 0, q ≥ c−a−d, G+q ≥ D/K and G+q ≥ min(c,D). At q=c the on-demand policy takes over. For D=0 interpret the coverage formula using the point case. This gives a frontier under the specified assumptions. A deterministic extra delay g can be reserved by reducing the readiness budget only if the certificate and permission are also valid at the later handoff. If an event invalidates every earlier A certificate, any successful new one must begin at or after t. A deadline w<c is then impossible, even with instantaneous event detection. If no recheck can start before detection, the corresponding lower bound is d+c.

**How to challenge this result.** At w=d the coverage length reduces to L−c, analogous to maintenance of temporally valid real-time data in [Xiong and Ramamritham](https://doi.org/10.1109/TC.2004.1275297). The argument also reduces to covering a line segment by equal intervals. The potential research contribution is mapping the dual boundary to a withheld action and testing loss of coverage when H and A share evidence. Priority for this exact characterization has not been established. Do not call a synthetic confirmation evidence of benefits to people.

**Expected value is a different question.** For a one-shot choice in which an advance check costs C and a reactive check costs C only on demand, let p denote demand probability and q the conditional probability that the early result is still valid and useful. If invalid early results trigger the same fallback, the extra expected checks are 1−pq. If a useful early result rescues a fraction r of otherwise missed opportunities of value V, the expected benefit is pqrV. Under just those assumptions advance work pays when pqrV > C(1−pq) plus expected contention, lookup and interruption costs. This is an illustrative decision calculation. A guaranteed minimum number of calls is not automatically a rational decision to spend them.

## 3. What the LRU arguments really establish

A fixed sequence of keys and an exogenous Boolean demand mask are required. One fully associative LRU store of equal-size entries starts empty with no expiry, concurrency or invalidation. A paid miss inserts one key. For k=0 deletion cannot increase calls. For k=1 they count runs, which cannot increase by deletion. For k≥2 a reversal needs k+1 distinct keys, at least k+1 eager misses, at least k+2 retained lookups and at least one skipped lookup. Hence length at least k+3. The manuscript's example attains it.

**Additional counting argument.** On a fixed alphabet of k+1 named keys all minimum examples have the form

    x, y1, …, yj, x, y(j+1), …, yk, x         1 ≤ j ≤ k−1.

Only the interior x is skipped and all y are distinct from each other and x. At minimum length exactly one deletion leaves k+2 requests, all misses. At least one key must repeat. For that repeat to miss, all other k keys must intervene, forcing the repeated key to occupy the two endpoints. The only deletion that could prevent this last miss in the full trace inserts x between them. Both pieces separated by the insertion must have fewer than k different keys, giving precisely the indicated split positions. Conversely every such split works. The number of trace and mask pairs is (k+1)! × (k−1). Exhaustive counts for k=2, 3, 4 are 6, 48, 360. No claim of historical priority.

**Refresh bound.** Take the same initial LRU state on both sides. When a skipped request hits, refresh recency without changing evidence validity. Delete only those skipped requests that would miss in the trace edited so far. Removing an LRU miss for x removes a paid call and can add at most one, at the next x. Intervening reuse distances for other keys cannot increase. Repeating this argument proves the result per key and hence for any fixed nonnegative cost per key, including fixed logical token counts. This is a corollary of the deletion argument in [Reineke and Salinger, proof of Theorem 6](https://arxiv.org/pdf/1510.03362#page=8). It does not bound queueing or lookup time and does not dominate ordinary deferral. Filtering accesses and refreshing recency has a relevant hardware precedent in [Jaleel et al., §III](https://www.jaleels.org/ajaleel/publications/micro2010-tla.pdf#page=3).

The minimum-length claim needs a cold start. For a warm two-slot cache with Y newest and X oldest, skip X in X,Z,X. Eager pays once, ordinary deferral twice. A shared store is covered by the deletion argument only if the entire interleaved reference order and charges remain fixed as assumed. No extension to TTL, variable sizes, FIFO, LFU, dynamic demand or asynchronous reorderings is claimed.
