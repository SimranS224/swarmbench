# Evidence notes

[Aggregate data](findings.json) · [Original decision table](evidence.json)

## ClinVar label changes

The BioHackBench archive study used the [ClinVar GRCh38 VCF archive](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/archive_2.0/). Compare January 6 with July 6 in 2025 and January 4 with July 6 in 2026. Require exactly three counted submissions and one germline conflict between benign or likely benign and uncertain significance, split 2–1. Follow the same Variation ID and coordinates with unchanged alleles. Exclude IDs eligible in 2025 from 2026. Genes and submitters may recur.

For each initial group, add both July single-label counts and divide by all eligible January records in the group. Compare these proportions by ratio and difference. Both years show the same direction. The interval does not tell us when changes happened or why. A case being resolved does not establish clinical accuracy. See [NCBI's classification guidance](https://www.ncbi.nlm.nih.gov/clinvar/docs/clinsig/).

## Finding a single substitution

The earlier audit sorted IDs numerically within each year and initial majority and split each group into batches of up to 14. It replaced each resolved entry with each still-conflicting entry in the same batch, one pair at a time. The reviewer knows the trusted batch. For consecutive labels, count a success only if one eligible ordered pair has that difference. For [Singer labels from Edgar Arakelyan's code](https://github.com/earakely-scale/erdos/blob/319a331ca64868ebbc68d98294c64b13314a2ac8/experiments/erdos530/check.py), the 182 ordered changes produce 182 different nonzero remainders modulo 183. This is a classical construction. One byte stores a checksum from 0 to 182. A 14-bit membership mask can instead represent the whole batch.

2025 had 4,742 planted changes across 1,777 batches. 2026 had 1,012 across 729. These are exhaustive controlled substitutions within these records. They do not estimate a real-world error rate. The OpenAgentSwarm handoff used two scripted roles on one host. Neither the checksum nor the counts protect against a deliberately forged report. The interactive slots are illustrative.

## Numerical reference coverage

A deterministic audit compared 11 simulated conditions to the one biomass series in the [archived Figure 4 CSV](https://github.com/sys-bio/Developing-a-workflow-for-creating-OMEX-files/tree/72e4c0693c2d5945587d58c4087a6faba1dc6c77/BIOMD0000000932/omex-Fig4). The comparison used the figure's biomass scaling and maximum absolute error divided by the archived range at 101 time points. A second code path shared the solver. The 1% threshold is a study choice. No inference about the correctness of the paper follows.

Only the [file selection study](order.html) used the recent 96-call search. These pages report earlier archive analyses too. The downloadable aggregates allow arithmetic checks. Independent replication of the records and simulations requires the original sources.
