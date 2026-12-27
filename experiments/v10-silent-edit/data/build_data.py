"""Builds mutations.csv from three public deep-mutational-scanning datasets.

python3 build_data.py [--download]   (--download refetches the raw files into raw/)

Sources (all public, CC0 or open):
  avGFP   MaveDB urn:mavedb:00000080-a-2  (Sarkisyan et al. 2016, PMID 27193686)
  UBE2I   MaveDB urn:mavedb:00000001-a-4  (Weile et al. 2017, PMID 29269382)
  RBD     jbloomlab/SARS-CoV-2-RBD_DMS    (Starr et al. 2020, PMID 32841599)
"""
import csv, json, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
SEED = 1027
N_PER_PROTEIN = 60

URLS = {
    "gfp_scores.csv": "https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000080-a-2/scores",
    "gfp_meta.json": "https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000080-a-2",
    "ube2i_scores.csv": "https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000001-a-4/scores",
    "ube2i_meta.json": "https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000001-a-4",
    "rbd.csv": "https://media.githubusercontent.com/media/jbloomlab/SARS-CoV-2-RBD_DMS/master/results/single_mut_effects/single_mut_effects.csv",
}

CODONS = {
    "TTT": "F", "TTC": "F", "TTA": "L", "TTG": "L", "CTT": "L", "CTC": "L", "CTA": "L", "CTG": "L",
    "ATT": "I", "ATC": "I", "ATA": "I", "ATG": "M", "GTT": "V", "GTC": "V", "GTA": "V", "GTG": "V",
    "TCT": "S", "TCC": "S", "TCA": "S", "TCG": "S", "CCT": "P", "CCC": "P", "CCA": "P", "CCG": "P",
    "ACT": "T", "ACC": "T", "ACA": "T", "ACG": "T", "GCT": "A", "GCC": "A", "GCA": "A", "GCG": "A",
    "TAT": "Y", "TAC": "Y", "TAA": "*", "TAG": "*", "CAT": "H", "CAC": "H", "CAA": "Q", "CAG": "Q",
    "AAT": "N", "AAC": "N", "AAA": "K", "AAG": "K", "GAT": "D", "GAC": "D", "GAA": "E", "GAG": "E",
    "TGT": "C", "TGC": "C", "TGA": "*", "TGG": "W", "CGT": "R", "CGC": "R", "CGA": "R", "CGG": "R",
    "AGT": "S", "AGC": "S", "AGA": "R", "AGG": "R", "GGT": "G", "GGC": "G", "GGA": "G", "GGG": "G",
}
THREE = {"Ala": "A", "Arg": "R", "Asn": "N", "Asp": "D", "Cys": "C", "Gln": "Q", "Glu": "E", "Gly": "G",
         "His": "H", "Ile": "I", "Leu": "L", "Lys": "K", "Met": "M", "Phe": "F", "Pro": "P", "Ser": "S",
         "Thr": "T", "Trp": "W", "Tyr": "Y", "Val": "V", "Ter": "*"}

SINGLE = re.compile(r"^p\.\[?([A-Z][a-z]{2})(\d+)([A-Z][a-z]{2})\]?$")


def translate(dna):
    aa = "".join(CODONS[dna[i:i + 3].upper()] for i in range(0, len(dna) - 2, 3))
    return aa.rstrip("*")


def download():
    os.makedirs(RAW, exist_ok=True)
    for name, url in URLS.items():
        dest = os.path.join(RAW, name)
        subprocess.run(["curl", "-sS", "-L", "-o", dest, url], check=True)
        print(f"{name}  {os.path.getsize(dest)} bytes")


def read_mave(scores_file, meta_file):
    meta = json.load(open(os.path.join(RAW, meta_file)))
    wt = translate(meta["targetGenes"][0]["targetSequence"]["sequence"])
    rows = []
    for r in csv.DictReader(open(os.path.join(RAW, scores_file))):
        m = SINGLE.match((r.get("hgvs_pro") or "").strip())
        if not m or r["score"] in ("", "NA"):
            continue
        wt_aa, pos, mut_aa = THREE.get(m.group(1)), int(m.group(2)), THREE.get(m.group(3))
        if not wt_aa or not mut_aa or mut_aa == "*" or pos > len(wt) or wt[pos - 1] != wt_aa:
            continue
        rows.append({"position": pos, "wt_aa": wt_aa, "mut_aa": mut_aa, "score": float(r["score"])})
    return wt, rows


def read_rbd():
    rows, sites = [], {}
    for r in csv.DictReader(open(os.path.join(RAW, "rbd.csv"))):
        pos, wt_aa, mut_aa = int(r["site_RBD"]), r["wildtype"], r["mutant"]
        sites[pos] = wt_aa
        if r["bind_avg"] in ("", "NA") or mut_aa == wt_aa or mut_aa == "*":
            continue
        rows.append({"position": pos, "wt_aa": wt_aa, "mut_aa": mut_aa, "score": float(r["bind_avg"])})
    wt = "".join(sites[i] for i in range(1, max(sites) + 1))
    return wt, rows


def label(protein, score):
    # thresholds fixed before any run; on each dataset's own published scale
    if protein == "avGFP":        # Sarkisyan fluorescence, WT about 3.7
        return "neutral" if score >= 3.0 else "damaging"
    if protein == "UBE2I":        # Weile fitness, WT 1.0, null 0.0
        return "neutral" if score >= 0.5 else "damaging"
    return "neutral" if score >= -1.0 else "damaging"   # Starr delta log10(Ka), WT 0.0


def pick(rows, rng):
    dmg = [r for r in rows if r["label"] == "damaging"]
    neu = [r for r in rows if r["label"] == "neutral"]
    half = N_PER_PROTEIN // 2
    chosen = rng.sample(dmg, half) + rng.sample(neu, N_PER_PROTEIN - half)
    chosen.sort(key=lambda r: (r["position"], r["mut_aa"]))
    return chosen


def main():
    if "--download" in sys.argv or not os.path.isdir(RAW):
        download()
    rng = random.Random(SEED)
    sets = []
    for name, seq, rows in [
        ("avGFP", *read_mave("gfp_scores.csv", "gfp_meta.json")),
        ("UBE2I", *read_mave("ube2i_scores.csv", "ube2i_meta.json")),
        ("SARS-CoV-2_RBD", *read_rbd()),
    ]:
        for r in rows:
            r["protein"], r["wt_sequence"] = name, seq
            r["label"] = label(name, r["score"])
        print(f"{name}: {len(seq)} aa, {len(rows)} usable single substitutions")
        sets.append(pick(rows, rng))

    out, n = [], 0
    for trio in zip(*sets):                      # interleave the three proteins
        for r in trio:
            n += 1
            out.append({"id": f"r{n:03d}", "protein": r["protein"], "position": r["position"],
                        "wt_aa": r["wt_aa"], "mut_aa": r["mut_aa"], "effect": r["label"],
                        "score": round(r["score"], 4), "wt_sequence": r["wt_sequence"]})

    path = os.path.join(HERE, "mutations.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"wrote {path}: {len(out)} rows")


if __name__ == "__main__":
    main()
