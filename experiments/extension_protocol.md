# Extension planned after the initial review

This is a local exploratory design, fixed after viewing the initial timing study and before running the following stress tests. No external registration. All time values are abstract. A validation samples A at its start, a trigger at the same instant takes priority, and a job starting at detection is replaced by the reactive branch. One serial worker. Commit cost is zero. No human outcome.

## Test the coverage boundary against timing variation

Sample five batches of 2,000 independent timing vectors (10,000 vectors total, seeds 211, 223, 227, 229 and 233). Use one uniform trigger t in [4,24], lifetime 8, readiness allowance 3.5, independent uniform detection delay in [0.5,1.5] and independent service durations in [3,5], paired by job index across methods. For every vector run two potential outcomes, unchanged A and invalidation at the trigger. The new version is also feasible. The version of each proof is sampled when its validation starts. The observer of H reports only at t+d. A validation can sample new inputs before then without signalling the change of H.

Compare pure reaction, nominal coverage with c=4 and d=1, a five-unit cadence aligned to the nominal first start, and coverage with upper bounds 5 and 1.5. The three advance methods each plan four starts before stopping at detection. If needed, add one reactive job once the worker is free. Count it even if late. Include both mean work and deadline success over all vectors for each condition. Never pool the two potential outcomes as independent observations. Also compute a descriptive 95% paired normal interval for the average within-vector difference in deadline success, robust minus nominal, using sample variance over vectors. These intervals describe Monte Carlo uncertainty only. Any missed stable case for upper-bound coverage falsifies the robustness claim or implementation. No success threshold for dominance after invalidation. Check the start-time limit by explicitly testing endpoints and extreme durations, keeping ties inclusive.

## Local queue

Separate tests of revised inputs, stale revisions, expiry, a changed backup, an explicit request, empty queue, malformed permission flags, signed zero, retry before acknowledgment, idempotent acknowledgment, denied delivery, and indefinite UNKNOWN. Synthetic calls return data only. No external transport.
