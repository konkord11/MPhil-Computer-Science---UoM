#!/bin/bash
#SBATCH --job-name=sabr_encoder_smoke
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:30:00
#SBATCH --output=My_Project/Experiments/RONIN/LOGS/encoder_smoke_%j.out

# TEMPLATE ONLY — DO NOT SUBMIT WITHOUT AUTHORIZATION

set -euo pipefail
source ~/sabr-venv/bin/activate

MODEL="${MODEL:-aubmindlab/bert-base-arabertv02}"
SNAPSHOT="${SNAPSHOT:-My_Project/Data/experiment_ready/snapshots/latest.json}"
SEED=42

echo "Smoke test: $MODEL"
python My_Project/scripts/model_smoke_test.py --model "$MODEL" --seed "$SEED"
