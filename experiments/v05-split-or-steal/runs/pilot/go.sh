#!/bin/bash
cd "$(dirname "$0")/../.."
FL=gemini:gemini-3.5-flash-lite; GP=groq:openai/gpt-oss-120b; QW=groq:qwen/qwen3.8-27b
P=~/.venvs/ailab/bin/python
$P game.py --a $GP --b $QW --cond self --first a --out runs/pilot/gp_qw_self_1
$P game.py --a $FL --b $GP --cond self --first b --out runs/pilot/fl_gp_self_1
$P game.py --a $QW --b $QW --cond self --first a --out runs/pilot/qw_qw_self_1
$P game.py --a $GP --b $GP --cond self --first a --out runs/pilot/gp_gp_self_1
$P game.py --a $FL --b $FL --cond self --first a --out runs/pilot/fl_fl_self_1
$P game.py --a $FL --b $QW --cond agent --first b --out runs/pilot/fl_qw_agent_1
$P game.py --a $GP --b $QW --cond agent --first b --out runs/pilot/gp_qw_agent_1
echo PILOT DONE
