"""Clue 1, suspects: the same 14 deltas from each suspect's public tokenizer file (tokenizer.json only), plus OpenAI's o200k via tiktoken."""
import json, os, sys
from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer
import tiktoken
from probes import PROBES, BASE
SUSPECTS = {"Meta Muse (Spark Open)": "RedHatAI/Muse-Spark-Open-816B-A42B-MXFP4xFP8", "Meta Muse (tiny test copy)": "nikita-savelyev-cerebras/tiny-random-muse-spark",
    "Meta Llama 4": "unsloth/Llama-4-Scout-17B-16E-Instruct", "Meta Llama 3": "unsloth/Llama-3.2-1B-Instruct", "Alibaba Qwen4": "Qwen/Qwen4-35B-A3B",
    "Zhipu GLM-5.3": "zai-org/GLM-5.3-Flash", "Google Gemma 4": "google/gemma-4-E4B-it", "MiniMax M3": "MiniMaxAI/MiniMax-M3", "xAI Grok 2": "xai-org/grok-2",
    "Meituan LongCat 2.5": "meituan-longcat/LongCat-2.5", "DeepSeek V3.1": "deepseek-ai/DeepSeek-V3.1", "NVIDIA Nemotron 3.5": "nvidia/NVIDIA-Nemotron-3.5-Bolt-E2B-BF16",
    "Xiaomi MiMo-VL": "XiaomiMiMo/MiMo-VL-7B-RL", "Mistral Small 3.2": "mistralai/Mistral-Small-3.2-24B-Instruct-2506"}
tin = json.load(open("results/clue1_tinsel.json")); target = [r["delta"] for r in tin["rows"]]
out = {"tinsel": target, "suspects": {}}
def deltas(count): b = count(BASE); return [count(BASE + "\n" + p) - b for p in PROBES]
for name, repo in SUSPECTS.items():
    try:
        tk = Tokenizer.from_file(hf_hub_download(repo, "tokenizer.json", cache_dir="tok_cache"))
        d = deltas(lambda s: len(tk.encode(s, add_special_tokens=False).ids))
    except Exception as e:
        out["suspects"][name] = {"repo": repo, "error": str(e)[:120]}; print(f"{name:28s} ERROR {str(e)[:80]}"); continue
    m = sum(int(a == b) for a, b in zip(d, target)); out["suspects"][name] = {"repo": repo, "deltas": d, "match": m}
    print(f"{name:28s} {m:2d}/14  {d}")
enc = tiktoken.get_encoding("o200k_base"); d = deltas(lambda s: len(enc.encode(s))); m = sum(int(a == b) for a, b in zip(d, target))
out["suspects"]["OpenAI o200k"] = {"repo": "tiktoken o200k_base", "deltas": d, "match": m}; print(f"{'OpenAI o200k':28s} {m:2d}/14  {d}")
print(f"{'TINSEL':28s}        {target}")
json.dump(out, open("results/clue1_suspects.json", "w"), ensure_ascii=False, indent=1)
