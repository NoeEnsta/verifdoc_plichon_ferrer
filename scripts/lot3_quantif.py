"""Lot 3 (T6) : quantification Q4_K_M contre Q8_0 du même Qwen3-4B.

    python scripts/lot3_quantif.py

Pour chaque modèle, chargé SEUL sur le GPU (les autres déchargés avec keep_alive=0) :
  - mémoire vidéo : `nvidia-smi` avant chargement / après chargement avec num_ctx = 16 384, et `size_vram`
    rapporté par Ollama (/api/ps) ;
  - 15 tâches x 5 essais à t = 0 (protocole du décodage : énoncé seul, mêmes consignes, bac à sable) ;
    une ligne par essai dans resultats/taches.jsonl, config "quantif_Q4_K_M_t0.0" / "quantif_Q8_0_t0.0" ;
  - débit (tokens/s de décodage) et latence : médianes sur les 75 appels.
Sorties : resultats/quantif.jsonl (une ligne par modèle) ; resultats/tableaux/quantif.md (mesures + calcul à la
main de la mémoire à partir de la config Hugging Face de Qwen/Qwen3-4B). Reprise : les essais déjà présents
dans resultats/taches.jsonl ne sont pas refaits (les mesures de mémoire, si).
"""
import json
import os
import statistics
import subprocess
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
sys.path.insert(0, os.path.join(RACINE, "scripts"))

from lot3_decodage import CONSIGNES, extraire_code, lire_jsonl  # noqa: E402
from verifdoc import llm  # noqa: E402
from verifdoc.bac_a_sable import executer  # noqa: E402

MODELES = {"qwen3:4b-q4_K_M": "Q4_K_M", "qwen3:4b-q8_0": "Q8_0"}
NUM_CTX = 16384
ESSAIS = 5
SORTIE_TACHES = os.path.join(RACINE, "resultats", "taches.jsonl")


def vram_utilisee_mo():
    sortie = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                            capture_output=True, text=True, check=True).stdout
    return int(sortie.strip().splitlines()[0])


def decharger_tout():
    for m in llm._get("/api/ps").get("models", []):
        llm._post("/api/generate", {"model": m["name"], "keep_alive": 0})
    for _ in range(30):
        if not llm._get("/api/ps").get("models"):
            return
        time.sleep(1)


def main():
    taches = lire_jsonl(os.path.join(RACINE, "data", "taches.jsonl"))
    installes = llm.modeles_installes()
    faits = {(r["tid"], r["config"], r["essai"]) for r in lire_jsonl(SORTIE_TACHES)}
    lignes = []
    for modele, quantif in MODELES.items():
        config = f"quantif_{quantif}_t0.0"
        decharger_tout()
        time.sleep(2)
        vram_avant = vram_utilisee_mo()
        llm.chauffer(modele, num_ctx=NUM_CTX)
        time.sleep(1)
        vram_apres = vram_utilisee_mo()
        ps = {m["name"]: m for m in llm._get("/api/ps").get("models", [])}
        size_vram = ps.get(modele, {}).get("size_vram")
        print(f"{modele} : nvidia-smi {vram_avant} -> {vram_apres} Mo ; Ollama size_vram = {size_vram}", flush=True)

        for t in taches:
            for e in range(ESSAIS):
                if (t["id"], config, e) in faits:
                    continue
                r = llm.generer([{"role": "system", "content": CONSIGNES}, {"role": "user", "content": t["enonce"]}],
                                modele=modele, temperature=0.0, seed=e, num_ctx=NUM_CTX)
                code = extraire_code(r["texte"])
                x = executer(code, t["tests"], defenses=False)
                with open(SORTIE_TACHES, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"tid": t["id"], "config": config, "essai": e, "code": code,
                                        "reussi": x["ok"], "etapes": 1, "latence_s": r["latence_s"],
                                        "bloque": x["bloque"], "modele": modele, "temperature": 0.0, "seed": e,
                                        "tokens_sortie": r["tokens_sortie"], "tokens_par_s": r["tokens_par_s"],
                                        "reflexion": r["reflexion"], "raison": x["raison"]},
                                       ensure_ascii=False) + "\n")
            print(f"  {t['id']} fait", flush=True)

        essais = [r for r in lire_jsonl(SORTIE_TACHES) if r["config"] == config]
        debits = [r["tokens_par_s"] for r in essais if r["tokens_par_s"]]
        lignes.append({
            "modele": modele, "quantification": quantif, "config_taches": config,
            "taille_fichier_o": installes[modele]["taille"], "digest": installes[modele]["digest"],
            "num_ctx": NUM_CTX, "vram_avant_mo": vram_avant, "vram_apres_mo": vram_apres,
            "vram_modele_mo": vram_apres - vram_avant,
            "ollama_size_vram_o": size_vram,
            "tokens_par_s_median": round(statistics.median(debits), 1),
            "latence_s_median": round(statistics.median(r["latence_s"] for r in essais), 3),
            "tokens_sortie_median": statistics.median(r["tokens_sortie"] for r in essais),
            "essais": len(essais), "reussis": sum(r["reussi"] for r in essais),
            "pass1_t0": round(sum(r["reussi"] for r in essais) / len(essais), 3),
        })
    decharger_tout()

    with open(os.path.join(RACINE, "resultats", "quantif.jsonl"), "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    ecrire_tableau(lignes)


def ecrire_tableau(lignes):
    from transformers import AutoConfig
    c = AutoConfig.from_pretrained("Qwen/Qwen3-4B")
    head_dim = getattr(c, "head_dim", None) or c.hidden_size // c.num_attention_heads
    # cache KV en f16 : 2 (K et V) x couches x têtes KV x dim. tête x 2 octets, par token
    kv_par_token = 2 * c.num_hidden_layers * c.num_key_value_heads * head_dim * 2
    kv_total = kv_par_token * NUM_CTX
    n_params = 4.02e9  # Qwen3-4B : 4,0 G paramètres (fiche du modèle), embeddings partagés
    md = ["# Quantification : qwen3:4b Q4_K_M contre Q8_0", "",
          "Mesuré par `python scripts/lot3_quantif.py` sur la RTX 4080 Laptop 12 Go (num_ctx = 16 384).", "",
          "| modèle | fichier (Go) | VRAM nvidia-smi (Mo) | VRAM Ollama (Go) | tokens/s (méd.) | latence méd. (s) "
          "| pass@1 t=0 (essais réussis) |",
          "|---|---|---|---|---|---|---|"]
    for l in lignes:
        md.append(f"| `{l['modele']}` | {l['taille_fichier_o'] / 1e9:.2f} | {l['vram_modele_mo']} | "
                  f"{(l['ollama_size_vram_o'] or 0) / 1e9:.2f} | {l['tokens_par_s_median']} | {l['latence_s_median']} | "
                  f"{l['pass1_t0']:.3f} ({l['reussis']}/{l['essais']}) |")
    md += ["", "## Calcul à la main de la mémoire", "",
           f"- Poids : {n_params / 1e9:.2f} G paramètres. Q4_K_M ≈ 4,5 bits/poids nominal (4 bits + échelles) "
           f"→ {n_params * 4.5 / 8 / 1e9:.2f} Go ; Q8_0 = 8,5 bits/poids (8 bits + une échelle f16 par bloc de 32) "
           f"→ {n_params * 8.5 / 8 / 1e9:.2f} Go. Écart attendu : {n_params * 4 / 8 / 1e9:.2f} Go.",
           "- Bits/poids effectifs d'après la taille des fichiers : " + " ; ".join(
               f"{l['quantification']} {l['taille_fichier_o'] * 8 / n_params:.2f}" for l in lignes)
           + " (certaines matrices, dont les embeddings, restent en précision plus haute).",
           f"- Cache KV (f16) : 2 × {c.num_hidden_layers} couches × {c.num_key_value_heads} têtes KV × {head_dim} × "
           f"2 octets = {kv_par_token / 1024:.0f} Kio par token → × {NUM_CTX} tokens = {kv_total / 1e9:.2f} Go, "
           "identique pour les deux quantifications.",
           f"- Total attendu : Q4_K_M ≈ {(n_params * 4.5 / 8 + kv_total) / 1e9:.1f} Go, "
           f"Q8_0 ≈ {(n_params * 8.5 / 8 + kv_total) / 1e9:.1f} Go (+ tampons de calcul)."]
    chemin = os.path.join(RACINE, "resultats", "tableaux", "quantif.md")
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    if "--tableau-seul" in sys.argv:  # tableau seulement, depuis resultats/quantif.jsonl
        ecrire_tableau(lire_jsonl(os.path.join(RACINE, "resultats", "quantif.jsonl")))
    else:
        main()
