"""Narração com a voz clonada do usuário (OmniVoice): gera frase por frase e junta com pausas controladas.
A amostra da voz NÃO vai para o repositório: passar em VOZ_REF (wav) e VOZ_REF_TXT (transcrição).
uso: VOZ_REF=ref.wav VOZ_REF_TXT=ref.txt python3 voz_braba.py PROJ [seg]"""
import sys, os, re, time
import numpy as np, soundfile as sf, torch, subprocess
from omnivoice.models.omnivoice import OmniVoice

PAUSA_FRASE, PAUSA_BLOCO, SR_OUT = 0.26, 0.48, 48000

def frases(txt):
    for par in [p.strip() for p in txt.split('\n\n') if p.strip()]:
        fs = [f for f in re.split(r'(?<=[.!?])\s+', re.sub(r'[\s"“”]+', ' ', par).strip()) if f]
        for i, f in enumerate(fs): yield f, (PAUSA_BLOCO if i == len(fs) - 1 else PAUSA_FRASE)

def trim(a, sr):
    """corta o silêncio das pontas (deixa 30 ms) e suaviza as emendas"""
    n = int(sr * 0.01); env = np.array([np.abs(a[i:i + n]).max() for i in range(0, len(a), n)])
    idx = np.where(env > env.max() * 0.025)[0]
    a = a[max(0, idx[0] * n - 3 * n):min(len(a), (idx[-1] + 1) * n + 3 * n)].copy()
    f = int(sr * 0.012); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    return a

def main(proj, seg='short'):
    t0 = time.time(); torch.manual_seed(722402)
    m = OmniVoice.from_pretrained('k2-fsa/OmniVoice', device_map='cpu', dtype=torch.float16)
    prompt = m.create_voice_clone_prompt(os.environ['VOZ_REF'], ref_text=open(os.environ['VOZ_REF_TXT'], encoding='utf-8').read().strip())
    sr = m.sampling_rate; out = []
    lst = list(frases(open(os.path.join(proj, 'script', seg + '.txt'), encoding='utf-8').read()))
    for i, (f, pausa) in enumerate(lst):
        a = m.generate(text=f, language='pt', voice_clone_prompt=prompt, num_step=32, guidance_scale=2.0, speed=1.0)[0]
        a = trim(np.asarray(a, dtype=np.float32).squeeze(), sr)
        out += [a, np.zeros(int(sr * (pausa if i < len(lst) - 1 else 0.1)), np.float32)]
        print(f'{i + 1}/{len(lst)} {len(a) / sr:.1f}s  {f}', flush=True)
    os.makedirs(os.path.join(proj, 'audio'), exist_ok=True)
    raw = os.path.join(proj, 'audio', seg + '_raw.wav'); wav = os.path.join(proj, 'audio', seg + '.wav')
    sf.write(raw, np.concatenate(out), sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-16:TP=-1.5', '-ar', str(SR_OUT), '-ac', '1', '-c:a', 'pcm_s16le', wav], check=True); os.remove(raw)
    d = len(np.concatenate(out)) / sr; n = sum(len(f.split()) for f, _ in lst)
    print(f'PRONTO {d:.1f}s, {n} palavras, {n / d:.2f} palavras/s, {(time.time() - t0) / 60:.1f} min', flush=True)

if __name__ == '__main__': main(*sys.argv[1:])
