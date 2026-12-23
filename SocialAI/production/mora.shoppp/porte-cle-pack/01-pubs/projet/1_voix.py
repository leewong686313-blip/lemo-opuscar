"""Voix off de synthèse (edge-tts) + minutage de chaque mot. Déjà fait : à relancer seulement si textes.json change.  python 1_voix.py [numéros]
Dans textes.json, {affiché|prononcé} sépare ce qui est écrit à l'écran de ce que dit la voix."""
import asyncio, edge_tts, json, os, re, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(D+'/textes.json', encoding='utf-8')); O = D+'/donnees'; PAUSE = .16; DEBUT = .12
async def une(txt, f):
    mots = []; c = edge_tts.Communicate(txt, 'fr-FR-HenriNeural', rate='+9%', boundary='WordBoundary')
    with open(f, 'wb') as h:
        async for m in c.stream():
            if m['type'] == 'audio': h.write(m['data'])
            elif m['type'] == 'WordBoundary': mots.append([m['offset']/1e7, m['duration']/1e7, m['text']])
    return mots
def lire(p):
    """-> texte affiché, texte prononcé, zones [(début, fin, affiché)] dans le texte prononcé."""
    dit, vu, Z = '', '', []
    for q in re.split(r'(\{.*?\})', p):
        if q[:1] == '{': a, b = q[1:-1].split('|'); Z.append((len(dit), len(dit)+len(b), a)); vu += a; dit += b
        else: vu += q; dit += q
    return vu, dit, Z
def ranger(mots, dit, Z):
    O = []; c = 0; prec = None
    for d, l, m in mots:
        m = m.strip('.,'); i = dit.index(m, c); c = i+len(m); z = next((z for z in Z if z[0] <= i < z[1]), None)
        if z and z is prec: O[-1][1] = d+l-O[-1][0]
        else: O.append([d, l, z[2] if z else m])
        prec = z
    return O
async def pub(n):
    t = DEBUT; ph = []; ent = []; os.makedirs(O+'/tmp', exist_ok=True)
    for i, p in enumerate(T[n]['phrases']):
        f = f'{O}/tmp/{n}-{i}.mp3'; p, dit, Z = lire(p); mots = ranger(await une(dit, f), dit, Z); a, b = mots[0][0], mots[-1][0]+mots[-1][1]; w = f[:-3]+'wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, a-.04):.3f}', '-t', f'{b-a+.16:.3f}', '-i', f, '-ar', '48000', '-ac', '1', w], check=True)
        ph.append(dict(texte=p, debut=round(t+.04, 3), fin=round(t+.04+b-a, 3), mots=[[round(t+.04+x-a, 3), round(t+.04+x-a+d, 3), m] for x, d, m in mots])); ent.append((w, t)); t += b-a+.16+PAUSE
    dur = round((t+.55)*24)/24; cmd = ['ffmpeg', '-v', 'error', '-y']; [cmd.extend(['-i', w]) for w, _ in ent]
    flt = ';'.join(f'[{i}]adelay={int(s*1000)}[a{i}]' for i, (_, s) in enumerate(ent))+';'+''.join(f'[a{i}]' for i in range(len(ent)))+f'amix={len(ent)}:normalize=0,apad=whole_dur={dur}[o]'
    subprocess.run(cmd+['-filter_complex', flt, '-map', '[o]', '-t', str(dur), f'{O}/voix-{n}.wav'], check=True)
    json.dump(dict(numero=n, nom=T[n]['nom'], accroche=T[n]['accroche'], duree=dur, images=round(dur*24), phrases=ph), open(f'{O}/pub-{n}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(n, dur, 's', [[p['debut'], len(p['mots'])] for p in ph])
async def main(): await asyncio.gather(*[pub(n) for n in (sys.argv[1:] or list(T))])
asyncio.run(main())
