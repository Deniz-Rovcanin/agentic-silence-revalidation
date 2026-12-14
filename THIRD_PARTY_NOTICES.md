# Third-party benchmark notices

The two scheduling inputs in `AI-Revalidation-Replication-v7.zip` are stored in
`AI-Revalidation-v7/schedule/inputs.json`. These notices accompany those inputs
wherever they appear in the replication package. Include this file and the
corresponding texts in `licenses/` when redistributing the historical archive
or the benchmark inputs separately.

## Google OR-Tools three-job example · `mini`

The machine assignments and processing times for eight operations in three jobs
are adapted from **Google for Developers, OR-Tools, “The Job Shop Problem”,
Example Problem**. Google created and shared the example under the
Creative Commons Attribution 4.0 International licence (CC BY 4.0).
The replication package represents the pairs as JSON arrays, preserving the
operation order, machine identifiers and processing times.

- [Original example](https://developers.google.com/optimization/scheduling/job_shop#example_problem)
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [included licence text](licenses/CC-BY-4.0.txt)
- [Google Developers Site Policies](https://developers.google.com/terms/site-policies)

Google separately licenses code samples on the source page under the
[Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).
The attributed material here is the numerical example in the documentation.

## Fisher–Thompson six-job instance · `ft06` (MT06)

H. Fisher and G. L. Thompson (1963), “Probabilistic learning combinations of
local job-shop scheduling rules,” in J. F. Muth and G. L. Thompson (eds.),
*Industrial Scheduling*, Prentice Hall, pp. 225–251.

The instance was obtained from `jobshop1.txt` in J. E. Beasley's OR-Library.
The collection credits Dirk C. Mattfeld and Rob J. M. Vaessens as contributors
of the instances in that file. The package transcribes the 36 machine and
processing-time pairs of FT06 into JSON, in their original order.

- [Source collection](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/jobshopinfo.html) · [data file, instance ft06](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/files/jobshop1.txt)
- [OR-Library licensing terms](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/legal.html) · [included copyright, MIT permission notice and disclaimer](licenses/OR-Library-MIT.txt)
