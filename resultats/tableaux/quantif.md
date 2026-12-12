# Quantification : qwen3:4b Q4_K_M contre Q8_0

Mesuré par `python scripts/lot3_quantif.py` sur la RTX 4080 Laptop 12 Go (num_ctx = 16 384).

| modèle | fichier (Go) | VRAM nvidia-smi (Mo) | VRAM Ollama (Go) | tokens/s (méd.) | latence méd. (s) | pass@1 t=0 (essais réussis) |
|---|---|---|---|---|---|---|
| `qwen3:4b-q4_K_M` | 2.62 | 5199 | 5.23 | 128.3 | 0.51 | 0.133 (10/75) |
| `qwen3:4b-q8_0` | 4.37 | 6867 | 6.97 | 85.0 | 0.741 | 0.267 (20/75) |

## Calcul à la main de la mémoire

- Poids : 4.02 G paramètres. Q4_K_M ≈ 4,5 bits/poids nominal (4 bits + échelles) → 2.26 Go ; Q8_0 = 8,5 bits/poids (8 bits + une échelle f16 par bloc de 32) → 4.27 Go. Écart attendu : 2.01 Go.
- Bits/poids effectifs d'après la taille des fichiers : Q4_K_M 5.22 ; Q8_0 8.69 (certaines matrices, dont les embeddings, restent en précision plus haute).
- Cache KV (f16) : 2 × 36 couches × 8 têtes KV × 128 × 2 octets = 144 Kio par token → × 16384 tokens = 2.42 Go, identique pour les deux quantifications.
- Total attendu : Q4_K_M ≈ 4.7 Go, Q8_0 ≈ 6.7 Go (+ tampons de calcul).
