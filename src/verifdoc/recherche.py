"""Recherche de passages : BM25 (codé ici), dense (multilingual-e5-small), hybride RRF.

    r = Recherche(passages, "bm25" | "dense" | "rrf")
    r.chercher("Comment découper une liste en blocs ?", k=5)  -> liste ordonnée de passages
"""
import math
import re
from collections import Counter

MODELE_DENSE = "intfloat/multilingual-e5-small"
K_RRF = 60

_MOT = re.compile(r"\w+", re.UNICODE)


def tokeniser(texte):
    """Mots en minuscules ; `get_in` reste un seul mot, `toolz.get_in` en donne deux."""
    return _MOT.findall(texte.lower())


class BM25:
    def __init__(self, textes, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.docs = [Counter(tokeniser(t)) for t in textes]
        self.longueurs = [sum(c.values()) for c in self.docs]
        self.moy = sum(self.longueurs) / max(len(self.docs), 1)
        n = len(self.docs)
        df = Counter()
        for c in self.docs:
            df.update(c.keys())
        # idf de BM25 (Robertson–Spärck Jones), avec +1 pour rester positif
        self.idf = {m: math.log(1 + (n - f + 0.5) / (f + 0.5)) for m, f in df.items()}

    def scores(self, requete):
        q = tokeniser(requete)
        res = []
        for c, l in zip(self.docs, self.longueurs):
            s = 0.0
            for m in q:
                tf = c.get(m, 0)
                if tf:
                    s += self.idf[m] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * l / self.moy))
            res.append(s)
        return res


_ENCODEUR = {}


def _encodeur():
    if not _ENCODEUR:
        import torch
        from transformers import AutoModel, AutoTokenizer
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        _ENCODEUR["tok"] = AutoTokenizer.from_pretrained(MODELE_DENSE)
        _ENCODEUR["mod"] = AutoModel.from_pretrained(MODELE_DENSE).to(dev).eval()
        _ENCODEUR["dev"] = dev
    return _ENCODEUR


def encoder(textes, prefixe, lot=32):
    """Plongements normalisés (moyenne des états cachés sur les tokens non masqués), préfixe e5 obligatoire."""
    import torch
    e = _encodeur()
    sorties = []
    with torch.no_grad():
        for i in range(0, len(textes), lot):
            b = e["tok"]([prefixe + t for t in textes[i:i + lot]], padding=True, truncation=True,
                         max_length=512, return_tensors="pt").to(e["dev"])
            h = e["mod"](**b).last_hidden_state
            m = b["attention_mask"].unsqueeze(-1).to(h.dtype)
            v = (h * m).sum(1) / m.sum(1)
            sorties.append(torch.nn.functional.normalize(v, dim=-1).cpu())
    return torch.cat(sorties)


class Recherche:
    METHODES = ("bm25", "dense", "rrf")

    def __init__(self, passages, methode="rrf"):
        if methode not in self.METHODES:
            raise ValueError(f"méthode inconnue : {methode}")
        self.passages, self.methode = list(passages), methode
        textes = [p["texte"] for p in self.passages]
        if methode in ("bm25", "rrf"):
            self.bm25 = BM25(textes)
        if methode in ("dense", "rrf"):
            self.vecteurs = encoder(textes, "passage: ")

    def _ordre_bm25(self, question):
        s = self.bm25.scores(question)
        return sorted(range(len(s)), key=lambda i: (-s[i], i))

    def _ordre_dense(self, question):
        q = encoder([question], "query: ")[0]
        s = (self.vecteurs @ q).tolist()
        return sorted(range(len(s)), key=lambda i: (-s[i], i))

    def ordre(self, question):
        if self.methode == "bm25":
            return self._ordre_bm25(question)
        if self.methode == "dense":
            return self._ordre_dense(question)
        score = Counter()
        for ordre in (self._ordre_bm25(question), self._ordre_dense(question)):
            for rang, i in enumerate(ordre, 1):
                score[i] += 1 / (K_RRF + rang)
        return sorted(score, key=lambda i: (-score[i], i))

    def chercher(self, question, k=5):
        return [dict(self.passages[i]) for i in self.ordre(question)[:k]]
