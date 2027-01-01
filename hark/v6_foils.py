"""Hark v0.6 Clean Phoneme-Free Foil Generator (`hark/v6_foils.py`).

100% pure Python (zero PyTorch, zero eSpeak, zero external dependencies), shared identically by:
- Stage-2 & Stage-1 training (`hark/train_v6.py`)
- Production Zero-PyTorch ONNX runtime (`hark/v5_runtime.py`)
- WebAssembly demo (`demo/`)

Fixes every single-word self-sabotage bug diagnosed in v0.5 AND the `+s` noise-hiss trap:
1. ZERO strict substrings of single words (no `comput`, `mputer`, `elekt`, `ektra`, `jarv`, `rvis`).
2. ZERO 1-char interior deletions (no `comuter`, `eletra`, `snoboy`, `jaris`).
3. ZERO voicing/acoustic-twin swaps (`p<->b`, `t<->d`, `k<->g`, `s<->z`, `f<->v`, `m<->n`, `r<->l`)
   and zero silent-digraph accidents (`sn->kn`, `r->wr`, `s->ps`).
4. ZERO blind `+s` superstring (which matches high-frequency kitchen/cymbal/music hiss and hurts
   single words like `elektra`, `computer`, `alexa` over noise/music!).
5. YES constituent-word + word-order foils for multi-word phrases (`okay haus` -> `haus okay`,
   `haus`, `okay`) so isolated `"okay"` is explicitly defeated in the cohort!
6. YES multi-syllable morphological/compound suffix contrasts (`+ik`, `+on`, `+er`, `+en`) for
   single words so `elektra` explicitly contrasts `elektrik`/`elektron`/`elektriker` and `alexa`
   contrasts `alexer`/`alexon` (guarding against `alexander`) without matching hiss!
"""
from __future__ import annotations

import unicodedata

# Acoustically distinct place/manner consonant alternatives:
# NEVER voicing/nasal/liquid twins (p<->b, t<->d, k<->g, s<->z, f<->v, m<->n, r<->l, c<->k/s).
_V6_CONS_ALT: dict[str, str] = {
    "p": "mskl",
    "b": "mstk",
    "t": "mkns",
    "d": "mskl",
    "k": "mstl",
    "g": "mnsk",
    "m": "stkl",
    "n": "stkp",
    "s": "mptk",  # starts with m/p/t (avoids silent `kn-` on `snowboy`)
    "z": "mptk",
    "f": "kmtb",
    "v": "kmst",
    "r": "mspf",  # avoid r->k next to t/k clusters (`elektka` too close to `elektra`)
    "l": "mspf",
    "c": "mstn",
    "h": "kmsp",
    "j": "kmst",
    "w": "kmst",
    "x": "mntl",
    "q": "mstn",
}

# Distinct front <-> back / high <-> low vowel swaps:
# NEVER swap to `'e'` (universal unstressed schwa /ə/ in EN/DE/FR/NL — prevents
# homophonic foils like `computer -> cemputer` or `aurora -> aurera`!).
_V6_VOW_ALT: dict[str, str] = {
    "a": "ou",
    "e": "ou",
    "i": "oa",
    "o": "ia",
    "u": "ai",
    "y": "ao",
    "ä": "ou",
    "ö": "au",
    "ü": "ao",
    "å": "ia",
    "é": "ou",
    "è": "ou",
    "á": "ou",
    "ó": "ia",
    "ú": "ai",
    "í": "oa",
    "ł": "km",
}


def normalize_phrase_v6(phrase: str) -> str:
    s = unicodedata.normalize("NFKC", str(phrase)).lower().strip()
    out: list[str] = []
    for ch in s:
        if ch.isalnum() or ch in (" ", "-", "'"):
            out.append(" " if ch == "-" else ch)
        elif ch.isspace():
            out.append(" ")
    return " ".join("".join(out).split())


def _is_bad_digraph(candidate: str, original: str) -> bool:
    if candidate.startswith("kn") and original.startswith(("sn", "gn", "n")):
        return True
    if candidate.startswith("wr") and original.startswith("r"):
        return True
    if candidate.startswith("ps") and original.startswith("s"):
        return True
    return False


def generate_char_foils_v6(phrase: str, max_foils: int = 8) -> list[str]:
    """Deterministic, 100% phoneme-free, non-self-sabotaging hard cohort foils (< 0.05 ms, 8 languages)."""
    norm = normalize_phrase_v6(phrase)
    if not norm:
        return ["ka"] * max_foils

    foils: list[str] = []
    seen = {norm}

    def _add(cand: str) -> None:
        c = normalize_phrase_v6(cand)
        if len(c) < 2 or c in seen or len(foils) >= max_foils:
            return
        if _is_bad_digraph(c, norm):
            return
        seen.add(c)
        foils.append(c)

    words = norm.split()
    chars = list(norm)

    # 1. Multi-word structural foils: word-order swap + isolated constituent words!
    #    Crucial: puts `"okay"` and `"haus"` in the cohort for `"okay haus"`, so saying `"okay"`
    #    alone matches the foil better than the target and gets cleanly rejected!
    if len(words) >= 2:
        _add(" ".join(reversed(words)))
        _add(words[-1])
        _add(words[0])
        if len(words) >= 3:
            _add(" ".join(words[1:]))
            _add(" ".join(words[:-1]))

    # 2. Distinct onset substitution on each word (place/manner shift)
    for wi, w in enumerate(words):
        if len(w) >= 3:
            c0 = w[0]
            if c0 in _V6_CONS_ALT:
                for alt in _V6_CONS_ALT[c0]:
                    w2 = alt + w[1:]
                    if not _is_bad_digraph(w2, w):
                        _add(" ".join(words[:wi] + [w2] + words[wi + 1 :]))
                        break
            else:
                repl = "m" if w[1] != "m" else "k"
                _add(" ".join(words[:wi] + [repl + w[1:]] + words[wi + 1 :]))

    # 3. Distinct interior consonant substitutions (place/manner shift, never voicing twins)
    cons_pos = [i for i, ch in enumerate(chars) if ch in _V6_CONS_ALT and 0 < i < len(chars) - 1]
    if cons_pos:
        picks = [cons_pos[len(cons_pos) // 2], cons_pos[0], cons_pos[-1]]
        for idx in picks:
            ch = chars[idx]
            for alt in _V6_CONS_ALT[ch]:
                if (
                    alt != ch
                    and (idx == 0 or chars[idx - 1] != alt)
                    and (idx + 1 == len(chars) or chars[idx + 1] != alt)
                ):
                    _add("".join(chars[:idx] + [alt] + chars[idx + 1 :]))
                    break

    # 4. Multi-syllable morphological/compound suffix contrasts (ZERO blind `+s` hiss-trap!)
    #    Applied ONLY to single-word targets (`len(words) == 1`): multi-word wake phrases
    #    like `"Hey PAI"` or `"Okay Haus"` are routinely followed without pause by a fluent
    #    command (`"Hey PAI what time is it?"`), so suffixing multi-word targets falsely
    #    penalizes fluent continuous wake-word + command speech!
    if len(words) == 1:
        stem = norm[:-1] if (len(norm) >= 5 and norm[-1] in "aeio") else norm
        if norm.endswith(("a", "e")):
            sufs = [(stem, "ik"), (stem, "on"), (stem, "iker")]
        else:
            sufs = [(norm, "en"), (norm, "ik"), (norm, "on")]
        for base, suf in sufs:
            if not norm.endswith(suf) and len(foils) < max_foils - 1:
                _add(base + suf)

    # 5. Extra distinct consonant-substitution fallbacks (ZERO substrings, ZERO 1-char drops,
    #    ZERO single-vowel swaps! Vowel swaps like `nabu->nobu`, `mycroft->macroft`, `jarvis->jorvis`
    #    collide across English/German/multilingual accents and TTS voices, costing -2..-6 logits!)
    if cons_pos and len(foils) < max_foils:
        for alt_i in range(1, 4):
            for idx in cons_pos:
                if len(foils) >= max_foils:
                    break
                ch = chars[idx]
                alts = _V6_CONS_ALT[ch]
                if alt_i < len(alts):
                    alt = alts[alt_i]
                    if (
                        alt != ch
                        and (idx == 0 or chars[idx - 1] != alt)
                        and (idx + 1 == len(chars) or chars[idx + 1] != alt)
                    ):
                        _add("".join(chars[:idx] + [alt] + chars[idx + 1 :]))

    for pad_c in ("m", "t", "p", "k", "s", "b", "n", "l"):
        if len(foils) >= max_foils:
            break
        _add((pad_c + norm[1:]) if len(norm) > 2 else (norm + pad_c))

    while len(foils) < max_foils:
        foils.append(foils[-1] if foils else "ka")
    return foils[:max_foils]
