# -*- coding: utf-8 -*-
"""Rebase das tabelas de legenda de um Short na transcricao nova.

Uso: python3 align_captions.py PROJ_DIR
Le PROJ/audio/words.json (transcricao Whisper) e PROJ/script/short.txt
(roteiro aprovado) e imprime, no formato do flat_scenes.py:
  _FIX = {...}        # 1 token errado -> palavra certa (texto; tempos intactos)
  removals = (...)    # indices de tokens inseridos pelo Whisper
  PATS novos          # sequencias de tokens -> palavra(s) da legenda
E simula a expansao da legenda e compara com o roteiro (PASS/FAIL).

Motivo: as tabelas antigas usavam indices fixos da transcricao original
(199 tokens). A cada nova transcricao (194 tokens em 2026-12-08) os
indices mudam e o build quebra com IndexError. Este script recalcula
tudo a partir da transcricao atual, por alinhamento com o roteiro.
"""
import json, os, re, sys, unicodedata, difflib

DIGITS = {'8': 'oito', '3': 'três', '5': 'cinco'}  # so digito -> extenso (um sentido so)
STYLE = {'tres': '3', 'oito': '8', 'cinco': '5', 'para': 'PRA'}  # chaves sem acento (fold)


def fold(s):
    s = re.sub(r'[^\wà-ú-]', '', s.lower())
    return ''.join(c for c in unicodedata.normalize('NFD', s)
                   if unicodedata.category(c) != 'Mn')


def norm(s):
    return re.sub(r'[^\wà-ú-]', '', s.lower())


def canon(s):
    f = fold(s)
    return DIGITS.get(f, f)


def read_text(path):
    for enc in ('utf-8', 'cp1252'):
        try:
            return open(path, encoding=enc).read()
        except UnicodeDecodeError:
            continue
    return open(path, encoding='utf-8', errors='replace').read()


def main():
    proj = sys.argv[1]
    words = json.loads(read_text(os.path.join(proj, 'audio', 'words.json')))['short']
    script = read_text(os.path.join(proj, 'script', 'short.txt'))
    script_words = script.split()

    # Pre-processamento: juntar tokens partidos por hifen ("segunda" + "-feira,").
    # Cada elemento guarda os indices brutos que cobre.
    merged = []  # (texto, [indices brutos])
    i = 0
    while i < len(words):
        txt, idxs = words[i][0], [i]
        while i + 1 < len(words) and words[i + 1][0].startswith('-'):
            i += 1
            txt += words[i][0]
            idxs.append(i)
        merged.append((txt, idxs))
        i += 1

    keys_t = [canon(t) for t, _ in merged]
    keys_s = [canon(w) for w in script_words]
    sm = difflib.SequenceMatcher(a=keys_t, b=keys_s, autojunk=False)

    fix, removals, pats = {}, [], []
    seen_pats = set()
    warnings = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            # token partido por hifen ("segunda" + "-feira,") precisa de PATS
            # para a legenda o juntar, mesmo alinhando certo.
            for k in range(i1, i2):
                if len(merged[k][1]) > 1:
                    pat = tuple(norm(words[r][0]) for r in merged[k][1])
                    rep = script_words[j1 + (k - i1)].upper()
                    if pat not in seen_pats:
                        seen_pats.add(pat)
                        pats.append((list(pat), rep))
            continue
        toks = merged[i1:i2]
        sws = script_words[j1:j2]
        if tag == 'delete':
            for _, idxs in toks:
                removals.extend(idxs)
            continue
        if tag == 'insert':
            warnings.append('roteiro sem token: %s' % sws)
            continue
        # replace
        if len(toks) == 1 and len(sws) == 1 and len(toks[0][1]) == 1:
            raw = toks[0][1][0]
            punct = re.search(r'[,.;:!?]+$', toks[0][0])
            base = re.sub(r'[,.;:!?]+$', '', sws[0])
            fix[raw] = base + (punct.group(0) if punct else '')
        else:
            # norm() de cada token bruto (sem juntar os partidos por hifen)
            pat = []
            for _, idxs in toks:
                for k in idxs:
                    pat.append(norm(words[k][0]))
            rep = ' '.join(STYLE.get(fold(w), w.upper()) for w in sws)
            key = tuple(pat)
            if key not in seen_pats:
                seen_pats.add(key)
                pats.append((pat, rep))

    # Simular a legenda como o flat_scenes.py faz (com PATS + _FIX + remocoes)
    fixed = [list(w) for w in words]
    for k, v in fix.items():
        fixed[k][0] = v
    kept = [w for i, w in enumerate(fixed) if i not in set(removals)]
    # aplicar PATS na ordem: primeiro os especificos, depois os genericos
    patmap = {}
    for pat, rep in pats:
        patmap[tuple(pat)] = rep
    # PATS antigos que continuam validos sao mantidos no ficheiro; aqui so
    # simulamos os novos + os genericos de digito/palavra unica.
    cap = []
    i = 0
    while i < len(kept):
        seg = [norm(w) for w, _, _ in kept[i:i + 4]]
        hit = None
        for ln in (4, 3, 2, 1):
            if tuple(seg[:ln]) in patmap:
                hit = (ln, patmap[tuple(seg[:ln])])
                break
        if hit:
            ln, rep = hit
            cap.append(rep)
            i += ln
        else:
            cap.append(kept[i][0].strip(',.'))
            i += 1
    # expandir palavras compostas (HÁ 3 -> há, três; ÀS 8 -> às, oito)
    # e algarismos soltos (8 -> oito), como o EXPAND do verify_captions.py
    expanded = []
    for w in cap:
        for piece in w.split():
            expanded.append(DIGITS.get(fold(piece), piece))
    exp_norm = [fold(w) for w in expanded]
    scr_norm = [fold(w) for w in script_words]
    ok = exp_norm == scr_norm
    print('_FIX = %s' % fix)
    print('removals = %s' % tuple(sorted(removals)))
    print('PATS novos = %s' % pats)
    if warnings:
        print('AVISOS: %s' % warnings)
    print('legenda simulada: %d palavras, expandida %d, roteiro %d -> %s'
          % (len(cap), len(exp_norm), len(scr_norm), 'PASS' if ok else 'FAIL'))
    if not ok:
        sm2 = difflib.SequenceMatcher(a=scr_norm, b=exp_norm, autojunk=False)
        for tag, a1, a2, b1, b2 in sm2.get_opcodes():
            if tag != 'equal':
                print('  DIFF %s roteiro[%d:%d]=%s legenda[%d:%d]=%s'
                      % (tag, a1, a2, scr_norm[a1:a2], b1, b2, exp_norm[b1:b2]))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
