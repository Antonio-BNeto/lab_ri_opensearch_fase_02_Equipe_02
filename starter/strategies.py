"""Fase 2: fusão de rankings e reranking.

Cada ranking é uma lista [(doc_id, score), ...] ordenada do melhor ao pior.
IDs são strings; scores são números finitos. Não altere os dados de entrada.

Alteração própria: RRF ponderado
--------------------------------
O RRF padrão dá o mesmo peso aos dois rankings:

    score(d) = 1/(k + rank_lex(d)) + 1/(k + rank_dense(d))

A variação ponderada multiplica a contribuição de cada sistema por um peso:

    score(d) = LEXICAL_WEIGHT * 1/(k + rank_lex(d)) + DENSE_WEIGHT * 1/(k + rank_dense(d))

Um documento ausente de um ranking não recebe contribuição daquele sistema.
Com LEXICAL_WEIGHT = DENSE_WEIGHT = 1.0 o resultado é idêntico ao RRF padrão
(é a linha "baseline" do comparison.csv). Os pesos ficam como constantes do
módulo para que a assinatura de `fuse_rankings` não mude; o notebook as altera
para medir cada variante, e o valor deixado aqui é o usado na entrega.
"""
import math

LEXICAL_WEIGHT = 1.0
DENSE_WEIGHT = 1.0


def _check_weight(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} deve ser um número finito e não negativo: {value!r}")
    return float(value)


def _sort_and_cut(scores, limit):
    """Ordena por score decrescente, doc_id crescente no empate, e corta em `limit`."""
    return sorted(scores.items(), key=lambda item: (-item[1], item[0]))[:max(int(limit), 0)]


def fuse_rankings(lexical, dense, k, limit):
    """Une os candidatos por RRF ponderado: soma peso/(k + posição), posição começando em 1.

    Retorna no máximo `limit` pares únicos (doc_id, score), em ordem decrescente
    de score. Em empate, ordena por doc_id crescente.
    """
    if isinstance(k, bool) or not isinstance(k, (int, float)) or not math.isfinite(k) or k < 1:
        raise ValueError("rrf_k deve ser >= 1")
    weights = (
        (_check_weight("LEXICAL_WEIGHT", LEXICAL_WEIGHT), lexical),
        (_check_weight("DENSE_WEIGHT", DENSE_WEIGHT), dense),
    )
    scores = {}
    for weight, ranking in weights:
        seen = set()
        rank = 0
        for doc_id, _ in ranking:
            doc_id = str(doc_id)
            if doc_id in seen:
                continue
            seen.add(doc_id)
            rank += 1
            scores[doc_id] = scores.get(doc_id, 0.0) + weight / (k + rank)
    return _sort_and_cut(scores, limit)


def rerank_candidates(query, candidates, documents, scorer, limit):
    """Reordena os candidatos com o CrossEncoder, sem incluir documentos novos.

    `documents` mapeia doc_id para {doc_id, title, text}. `scorer.predict` recebe
    pares (query, texto_do_documento) e devolve um score por par. Retorna no
    máximo `limit` pares únicos (doc_id, score), ordenados por score decrescente
    e doc_id crescente no empate.
    """
    doc_ids = []
    seen = set()
    for doc_id, _ in candidates:
        doc_id = str(doc_id)
        if doc_id not in seen:
            seen.add(doc_id)
            doc_ids.append(doc_id)
    if not doc_ids:
        return []

    missing = [d for d in doc_ids if d not in documents]
    if missing:
        raise KeyError(f"Candidatos sem documento correspondente: {missing[:5]}")

    def text_of(doc):
        return ((doc.get("title") or "").strip() + "\n" + (doc.get("text") or "").strip()).strip()

    pairs = [(query, text_of(documents[d])) for d in doc_ids]
    raw = scorer.predict(pairs)
    raw = raw.tolist() if hasattr(raw, "tolist") else list(raw)
    if len(raw) != len(pairs):
        raise ValueError(f"scorer devolveu {len(raw)} scores para {len(pairs)} pares")
    scores = {}
    for doc_id, value in zip(doc_ids, raw):
        value = float(value)
        if not math.isfinite(value):
            raise ValueError(f"Score não finito para {doc_id}: {value}")
        scores[doc_id] = value
    return _sort_and_cut(scores, limit)
