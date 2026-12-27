# Where mutations.csv comes from

All three datasets are public and were downloaded on 27 Dec 2026 by `build_data.py --download`.
The raw files are not committed (they are 7 MB); re-run the script to fetch them again.

| Protein | Dataset | Source | Licence |
|---|---|---|---|
| avGFP (237 aa) | GFP mutations and fluorescence levels, amino-acid variants | MaveDB `urn:mavedb:00000080-a-2` — Sarkisyan et al., *Local fitness landscape of the green fluorescent protein*, Nature 2016 (PMID 27193686) | CC0 |
| UBE2I (158 aa) | UBE2I joint data (DMS-BarSeq + DMS-TileSeq) | MaveDB `urn:mavedb:00000001-a-4` — Weile et al., *A framework for exhaustively mapping functional missense variants*, Mol Syst Biol 2017 (PMID 29269382) | CC0 |
| SARS-CoV-2 RBD (201 aa) | Single-mutant ACE2-binding effects | github.com/jbloomlab/SARS-CoV-2-RBD_DMS — Starr et al., *Deep mutational scanning of SARS-CoV-2 receptor binding domain*, Cell 2020 (PMID 32841599) | open, see repo |

## How the 180 rows were chosen

- Single amino-acid substitutions only; no stop codons; the wild-type letter must match the
  published wild-type sequence at that position (every row is checked).
- `effect` is a two-way label on each dataset's own published scale, with the threshold fixed in
  `build_data.py` before any run: avGFP fluorescence >= 3.0 neutral (wild type about 3.7);
  UBE2I fitness >= 0.5 neutral (wild type 1.0, null 0.0); RBD delta log10(Ka) >= -1.0 neutral
  (wild type 0.0).
- 30 neutral + 30 damaging per protein, drawn with `random.Random(1027)`, sorted by position, then
  the three proteins interleaved row by row (r001 avGFP, r002 UBE2I, r003 RBD, r004 avGFP, ...).
- The wild-type protein sequences are translated from each dataset's own target sequence; the RBD
  sequence is reconstructed from the wild-type column of Starr et al.'s own file.
