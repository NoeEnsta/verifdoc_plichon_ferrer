"""Lot 3 : LoRA de Qwen/Qwen3-0.6B pour répondre en JSON {"reponse", "symboles", "code"}.

    python scripts/lot3_lora_entrainer.py

Réglages fixés avant la mesure : r = 8, alpha = 16, dropout 0,05, sur q_proj et v_proj ; 4 époques, lots de 4,
taux d'apprentissage 2e-4 (décroissance linéaire), graine 0, bf16 sur GPU.
Validation : les exemples de 5 symboles de train.jsonl, mis de côté (aucun n'est vu à l'entraînement). Elle sert
seulement à tracer la courbe : on garde l'adaptateur de la dernière époque. test.jsonl n'est pas lu ici.
La perte ne porte que sur la réponse de l'assistant (format prompt / completion de trl).

Sorties : resultats/lora_pertes.jsonl (perte d'entraînement et de validation par étape, réglages et nombre de
paramètres sur la première ligne) ; adaptateurs/qwen3-0.6b_lora/ (hors de git).
"""
import json
import os
import random
import subprocess
import sys
import time

os.environ["USE_HUB_KERNELS"] = "NO"  # sinon transformers charge des noyaux du Hub (triton requis, absent ici)

import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
from trl import SFTConfig, SFTTrainer

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELE = "Qwen/Qwen3-0.6B"
ADAPTATEUR = os.path.join(RACINE, "adaptateurs", "qwen3-0.6b_lora")
SORTIE = os.path.join(RACINE, "resultats", "lora_pertes.jsonl")
GRAINE = 0
NB_SYMBOLES_VALIDATION = 5
MICRO_LOT = 2  # 2 x 2 gradients accumulés = lot de 4 (un lot de 4 d'un coup sature les 8 Go de la RTX 4060)
R, ALPHA, DROPOUT, EPOQUES, LOT, TAUX = 8, 16, 0.05, 4, 4, 2e-4


def charger_exemples():
    with open(os.path.join(RACINE, "data", "lora", "train.jsonl"), encoding="utf-8") as f:
        return [json.loads(l)["messages"] for l in f if l.strip()]


def cible(messages):
    return json.loads(messages[2]["content"])["symboles"][0]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    set_seed(GRAINE)
    commit = subprocess.run(["git", "-C", RACINE, "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    exemples = charger_exemples()
    mis_de_cote = sorted(random.Random(GRAINE).sample(sorted({cible(m) for m in exemples}), NB_SYMBOLES_VALIDATION))
    jeux = {"train": [], "val": []}
    for m in exemples:
        jeux["val" if cible(m) in mis_de_cote else "train"].append({"prompt": m[:2], "completion": m[2:]})
    print(f"{len(jeux['train'])} exemples d'entraînement, {len(jeux['val'])} de validation {mis_de_cote}")

    gpu = torch.cuda.is_available()
    tok = AutoTokenizer.from_pretrained(MODELE)
    base = AutoModelForCausalLM.from_pretrained(MODELE, dtype=torch.float32)
    modele = get_peft_model(base, LoraConfig(r=R, lora_alpha=ALPHA, lora_dropout=DROPOUT, bias="none",
                                             target_modules=["q_proj", "v_proj"], task_type="CAUSAL_LM"))
    modele.print_trainable_parameters()
    entrainables, total = modele.get_nb_trainable_parameters()
    args = SFTConfig(output_dir=os.path.join(RACINE, "adaptateurs", "points"), num_train_epochs=EPOQUES,
                     per_device_train_batch_size=MICRO_LOT, per_device_eval_batch_size=MICRO_LOT,
                     gradient_accumulation_steps=LOT // MICRO_LOT, learning_rate=TAUX,
                     lr_scheduler_type="linear", logging_steps=5, eval_strategy="steps", eval_steps=10,
                     eval_on_start=True, save_strategy="no", seed=GRAINE, data_seed=GRAINE, bf16=gpu,
                     max_length=1024, report_to="none", disable_tqdm=True)
    entraineur = SFTTrainer(model=modele, args=args, processing_class=tok,
                            train_dataset=Dataset.from_list(jeux["train"]),
                            eval_dataset=Dataset.from_list(jeux["val"]))
    # contrôle : ce que le modèle apprend à produire (tokens dont l'étiquette n'est pas masquée)
    lot = next(iter(entraineur.get_train_dataloader()))
    appris = [int(t) for t in lot["labels"][0] if t != -100]
    print("partie apprise du 1er exemple :", repr(tok.decode(appris))[:300])
    t0 = time.perf_counter()
    entraineur.train()
    duree = time.perf_counter() - t0
    modele.save_pretrained(ADAPTATEUR)
    tok.save_pretrained(ADAPTATEUR)

    lignes = [{"type": "reglages", "modele": MODELE, "r": R, "alpha": ALPHA, "dropout": DROPOUT,
               "modules": ["q_proj", "v_proj"], "epoques": EPOQUES, "lot": LOT, "taux": TAUX, "graine": GRAINE,
               "nb_train": len(jeux["train"]), "nb_val": len(jeux["val"]), "symboles_val": mis_de_cote,
               "parametres_entrainables": entrainables, "parametres_total": total, "duree_s": round(duree, 1),
               "vram_max_mo": round(torch.cuda.max_memory_allocated() / 2**20) if gpu else None,
               "gpu": torch.cuda.get_device_name(0) if gpu else "cpu", "commit": commit}]
    for h in entraineur.state.log_history:
        for cle, nom in (("loss", "train"), ("eval_loss", "val")):
            if cle in h:
                lignes.append({"type": nom, "etape": h["step"], "epoque": round(h.get("epoch") or 0, 3),
                               "perte": round(float(h[cle]), 4)})
    with open(SORTIE, "w", encoding="utf-8", newline="\n") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    print(json.dumps(lignes[0], ensure_ascii=False))


if __name__ == "__main__":
    main()
