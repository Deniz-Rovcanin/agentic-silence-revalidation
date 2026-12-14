# When Should an AI Reconsider Its Silence?

**Selective Revalidation and the Cost of Timely Intervention in AI Agents**  
Deniz Rovcanin · Independent research whitepaper · Version 8.1 · 14 December 2026

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25171395.svg)](https://doi.org/10.5281/zenodo.25171395)

**Published preprint:** [10.5281/zenodo.25171395](https://doi.org/10.5281/zenodo.25171395) · **Author:** [ORCID 0009-0001-9191-1592](https://orcid.org/0009-0001-9191-1592)

Start with [the paper](paper/When-Should-an-AI-Reconsider-Its-Silence-v8.1.pdf). The [editable source](paper/manuscript.md) and rendering code are in the same directory. The [technical notes](paper/formal_notes.md) expand the proofs. The main result is an exact readiness bound for one serial worker with stable backup evidence. Its stated conditions matter. No human received a suggestion.

## Release note

Version 8.1 is an editorial revision: it clarifies the three contributions, the six scripted timing observations, the hard-bound assumption and the absence of formal peer review. No experimental scripts, stored measurements, numerical results or mathematical formulas have been changed. The historical v8 controller and v7 archive retain their original version labels. This public distribution includes [third-party benchmark notices](THIRD_PARTY_NOTICES.md) and the corresponding licence texts in `licenses/`. See [RIGHTS.md](RIGHTS.md) for the scope of those terms.

## Licence and redistribution

The author's original research text, documentation, figures, datasets and
results are licensed under CC BY 4.0; the author's original software code is
licensed under MIT. See [RIGHTS.md](RIGHTS.md) for the exact scope and
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for exceptions and upstream
attributions. The outer rights statement covers original material inside the
unchanged historical v7 ZIP as well; keep the notices and relevant licence texts
with any separately redistributed copies. This licensing-only packaging update
does not alter the manuscript version (8.1), PDF, code, or experimental evidence.

## Run the offline verification

Unzip the release and enter its top directory. Use Python 3.12, tested with 3.12.16. Only the separate scheduling cross-check needs NumPy. For a fresh environment with Internet access, install the dependency with `python3 -m pip install -r requirements.txt`. With that dependency installed, no network or credentials are used by the runner.

```sh
python3 -B verify.py
python3 -B verify.py --full
```

Keep Python assertions enabled. The runner verifies the pinned v7 archive, extracts it into temporary storage and runs the two original audits. It runs the v8 queue tests and regenerates the numerical results in a temporary directory. It compares generated CSV rows, including the raw simulations, and printed summaries. The full run adds the ten-million-case LRU enumeration and bytewise comparison of the regenerated v7 schedule files. Stop on an exception or mismatch. A successful full run ends with “Complete. No model inference, timing remeasurement or message delivery.”

The top-level manifest covers the release files other than itself. A successful digest comparison checks file consistency. It cannot attest to the origin or collection date of a measurement. Keep one unmodified release for verification. Edit only a working copy.

## Navigate the evidence

| Paper | Code | Main output and interpretation |
|---|---|---|
| Tables 1–3 | experiments/audit_logs.py | log-check.txt recomputes the 1,836 saved choices, decision paths, in-sample keyword rule and crossed-note diagnostic. |
| Table 4 | AI-Revalidation-Replication-v7.zip, cache_study.py | results/cache_replay.csv holds matched call counts. Select model 3, skip_if_over_budget 0, eager and defer. |
| Figure 1 and Table 5 | experiments/audit_logs.py | opening_times.csv contains all 18 window starts. Each duration is a recorded update in milliseconds. The logs do not contain delivery deadlines. |
| Figure 2 and Theorem 2 | experiments/timing.py and variation.py | bounds.csv checks the inverse bound. The function cover computes planned starts, returns an empty list for on-demand work and None if infeasible. |
| Table 6 | experiments/timing.py | episodes.csv has five policy rows per seed and episode. Blank trigger, readiness and delay mean no trigger. policies.csv has denominators for all conditions. |
| Table 7 and Figure 3 | experiments/variation.py | variation_rows.csv pairs both A conditions and all four policies by seed and index. variation.csv and variation.txt give aggregates and paired contrasts. |
| Table 8 | experiments/controller_probes.py | controller_probes.txt documents the v7 input faults and 512 histories. The original action counts are in the v7 results/metrics.json file. |
| Local handoff | reference/controller_v8.py and test_v8.py | A separate serial reference, checked by 12 tests. No inference or network transport. |
| Appendix A | experiments/lru_review_v7.py | lru-results.txt gives all three exhaustive grids. Counts refer to fixed alphabets and lengths. |
| Appendix B | experiments/schedule_compare.py | Independent calculation on the original machine orders. The diagnostic log is in Bosnian. Table B2 reports the matched comparison in English. |

All v8 computation scripts and their generated outputs are in experiments unless otherwise indicated. The original v7 package is a frozen input, including its PDF and its older controller and scheduling supplement. The version 8.1 manuscript and updated queue are outside that nested archive. The v7 inference logs were preserved. A new inference run requires the external weights named in its models.json, subject to the publisher's terms. See its README for that optional workflow.

## How to interpret the experiments

The [first local protocol](experiments/protocol.md) records when the initial simulation design was chosen. The [extension protocol](experiments/extension_protocol.md) was written after seeing those results and before the variable-duration experiment. Neither was externally registered. All simulations are exploratory. The variable experiment uses the same 10,000 vectors twice so the two potential outcomes must remain paired. Monte Carlo intervals are normal approximations based on the sample standard deviation of within-vector differences divided by the square root of the vector count. They describe only the specified simulation.

The v8 queue is a local prototype. Its caller owns complete snapshots, trusted cue generation, current authority, monotonic time and definitive acknowledgements. The timing experiments model separate scheduling policies. They do not measure the queue's wall-clock speed, realistic model latencies, human response or transport reliability. The v8 queue is not substituted into historical v7 trials.

## Edit or rebuild the paper

The prose is in paper/manuscript.md. Each horizontal divider starts a new page. Three figure markers load paired data or draw the worked example. The fixed layout and table widths in paper/build.py correspond to this edition. Rebuild with ReportLab 4.4.9 using a Mac with Georgia and Arial, or set PAPER_FONTS to a directory containing those licensed font families. This release was rendered on Linux with DejaVu Serif and Arimo installed; the builder prefers Georgia and Arial if available, then those Linux families, then ReportLab Vera. Layout can differ across fonts. No fonts are redistributed separately.

```sh
python3 -m pip install -r paper/requirements.txt
python3 -B paper/build.py revised-paper.pdf
```

The release PDF can be read without any Python dependencies. The archival publication is available at [10.5281/zenodo.25171395](https://doi.org/10.5281/zenodo.25171395). This GitHub companion copy updates the README, citation metadata and file manifest and includes the [archival verification report](verification-zenodo.txt). The report refers to the ZIP published on Zenodo, not this GitHub distribution. The manuscript, code, experimental data and historical archive are unchanged. CITATION.cff and citation.bib contain the updated bibliographic details. The [rights statement](RIGHTS.md) covers the author’s material. The benchmark notices document the upstream terms for the two scheduling inputs.
