"""Verificação final das legendas do Short #33 contra o roteiro aprovado.
Uso (no pc-lucas): python3 projetos/short-chefe/verify_captions.py
Saída só ASCII (o console SSH é cp1252) — os textos são comparados já normalizados."""
import os, re, html as H, unicodedata, difflib

PROJ = os.path.dirname(os.path.abspath(__file__))
doc = open(os.path.join(PROJ, 'hf', 'index.html'), encoding='utf-8').read()
print('FFFD count:', doc.count('\ufffd'))

# --- legendas: extrai .word em ordem ---
pat = re.compile(r'<div id="([^"]+)" class="([^"]+)"[^>]*data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*>(.*?)</div>', re.S)
words = []
for m in pat.finditer(doc):
    cid, cls, st, du, inner = m.groups()
    if 'word' not in cls:
        continue
    words.append((H.unescape(re.sub(r'<[^>]+>', '', inner)).strip(), float(st), float(st) + float(du)))
print('caption words in HTML:', len(words))

fold = lambda s: ''.join(c for c in unicodedata.normalize('NFD', re.sub(r'[^\wà-ú-]', '', s.lower())) if unicodedata.category(c) != 'Mn')
EXPAND = {'SEGUNDA-FEIRA,': ['segunda-feira'], 'ÀS 8': ['às', 'oito'], 'ESCRITÓRIO': ['escritório'],
 'PRÓPRIA CABEÇA.': ['própria', 'cabeça'], 'CABEÇA': ['cabeça'], 'HÁ 3': ['há', 'três'],
 'ALGUÉM': ['alguém'], 'ALMOÇO.': ['almoço'], 'ALMOÇO,': ['almoço'], 'RELATÓRIO': ['relatório'],
 'ÀS': ['às'], 'AMANHÃ DE MANHÃ': ['amanhã', 'de', 'manhã'], 'ENTÃO,': ['então'],
 '5': ['cinco'], '8': ['oito'], '3': ['três'], 'PRA': ['para']}
cap_words = []
for w, a, b in words:
    cap_words.extend(EXPAND.get(w, [w]))
cap_norm = [fold(w) for w in cap_words]

script = """E se você ouvisse os pensamentos do seu chefe? Na segunda-feira, às oito da manhã, o Rafa entra no escritório e escuta a voz do chefe dentro da própria cabeça. Na primeira reunião do dia, o chefe sorri e diz que o projeto está ótimo, enquanto na cabeça dele o Rafa escuta que o prazo já estourou há três dias e que alguém vai pagar por isso antes do almoço. No almoço, o chefe elogia o relatório do Rafa na frente de todo mundo, e ao mesmo tempo o Rafa escuta que o aumento já foi decidido para outra pessoa, e que o nome dele nem chegou a ser discutido na reunião da diretoria. Às cinco da tarde, o chefe chama o Rafa na sala dele, e antes de abrir a boca o Rafa já escuta que amanhã de manhã ele vai ser demitido, então ele entrega o projeto pronto, com todos os números, e deixa o chefe sem saber o que dizer. E você, se ouvisse o que o seu chefe pensa de verdade, continuava trabalhando lá ou pedia demissão na hora?"""
script_words = [fold(w) for w in re.findall(r"[A-Za-zÀ-ú]+(?:-[A-Za-zÀ-ú]+)?", script)]
print('script words:', len(script_words), '| cap words (expanded):', len(cap_norm))
sm = difflib.SequenceMatcher(a=script_words, b=cap_norm, autojunk=False)
bad = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != 'equal':
        bad += 1
        print('DIFF', tag, 'script[%d:%d]=%s' % (i1, i2, script_words[i1:i2]), 'cap[%d:%d]=%s' % (j1, j2, cap_norm[j1:j2]))
print('caption diff:', 'PASS - legenda igual ao roteiro' if bad == 0 else 'FAIL - %d diferencas' % bad)

# --- overlays: cada texto esperado tem de existir no HTML ---
expected = ['OUVE PENSAMENTOS?', '08:00', 'SEGUNDA-FEIRA', 'REUNIÃO', 'O CHEFE DIZ', 'PROJETO ÓTIMO',
 'SORRI…', 'PRAZO', 'ESTOUROU HÁ 3 DIAS', 'ALGUÉM VAI PAGAR', 'ANTES DO ALMOÇO', 'ALMOÇO',
 'O CHEFE ELOGIA', 'RELATÓRIO DO RAFA', 'NA FRENTE DE TODO MUNDO', 'AUMENTO', 'OUTRA PESSOA',
 'NOME NEM DISCUTIDO', 'NA DIRETORIA', '17:00', 'CHEFE', 'AMANHÃ, DEMITIDO.', 'PROJETO',
 'PRONTO', 'COM TODOS', 'OS NÚMEROS', 'SEM SABER O QUE DIZER', 'E VOCÊ?', 'RAFA',
 'CONTINUAVA OU PEDIA DEMISSÃO?']
missing = [e for e in expected if H.escape(e) not in doc and e not in doc]
print('overlays expected:', len(expected), '| missing:', missing if missing else 'none')
# os 4 'o' restaurados presentes?
restored = [(w, a, b) for w, a, b in words if w == 'O']
print("restored 'O' words:", len(restored), [round(a, 2) for _, a, _ in restored])
# o 'O' extra de 'todo o mundo' tem de ter sumido: nenhum 'O' entre TODO e MUNDO
seq = [w for w, _, _ in words]
print('TODO MUNDO adjacente:', ('TODO' in seq and 'MUNDO' in seq and seq.index('MUNDO') == seq.index('TODO') + 1))
