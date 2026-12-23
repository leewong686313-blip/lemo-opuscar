"""Textes à l'écran (PNG), sous-titres, bruitages d'origine et mixage. Déjà fait : à relancer si textes.json ou choregraphie.py change.  python 2_textes.py"""
import json, os, re, subprocess, sys, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, D); import choregraphie as C
NUIT, ORANGE, BLANC = (13, 27, 62, 255), (255, 98, 0, 255), (255, 255, 255, 255); F = lambda t: ImageFont.truetype(D+'/polices/Baloo2-ExtraBold.ttf', t); SR = 48000
def pastille(L, taille, fond=BLANC, marge=(38, 14), rayon=None, ombre=True, actif=None, inter=1.02):
    """L = lignes ; chaque ligne = liste de (texte, couleur)."""
    f = F(taille); esp = f.getlength(' '); larg = [sum(f.getlength(t) for t, _ in l)+esp*(len(l)-1) for l in L]; h = taille*inter; w, H = max(larg)+2*marge[0], h*len(L)+2*marge[1]; o = 34 if ombre else 4; im = Image.new('RGBA', (round(w)+2*o, round(H)+2*o)); r = rayon or min(46, H/2)
    if ombre and fond: q = Image.new('RGBA', im.size); ImageDraw.Draw(q).rounded_rectangle((o, o+10, o+w, o+10+H), r, (10, 24, 60, 70)); im = q.filter(ImageFilter.GaussianBlur(12))
    d = ImageDraw.Draw(im); fond and d.rounded_rectangle((o, o, o+w, o+H), r, fond); y = o+marge[1]+h/2
    for l, lw in zip(L, larg):
        x = o+marge[0]+(w-2*marge[0]-lw)/2
        for t, c in l: d.text((x, y+taille*.045), t, font=f, fill=c, anchor='lm'); x += f.getlength(t)+esp
        y += h
    return im
def pile(*ims, recouvre=30):
    w = max(i.width for i in ims); h = sum(i.height for i in ims)-recouvre*(len(ims)-1); S = Image.new('RGBA', (w, h)); y = 0
    for i in ims: S.alpha_composite(i, ((w-i.width)//2, y)); y += i.height-recouvre
    return S
def titre(l1, l2):
    f1 = next(t for t in range(150, 40, -2) if F(t).getlength(l1) < 830); q = pastille([[(l1, NUIT)]], f1, None, (20, 0), ombre=False); return pile(q, pastille([[(l2, BLANC)]], 66 if F(66).getlength(l2) < 760 else 58, ORANGE, (40, 10)), recouvre=22)
def message(noms, k):
    """Bulle de message du client ; k lettres déjà tapées."""
    w, h = 800, 210+76*len(noms); o = 34; im = Image.new('RGBA', (w+2*o, h+2*o)); q = im.copy(); ImageDraw.Draw(q).rounded_rectangle((o, o+12, o+w, o+12+h), 48, (10, 24, 60, 80)); im = q.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im); d.rounded_rectangle((o, o, o+w, o+h), 48, BLANC)
    d.ellipse((o+34, o+28, o+98, o+92), fill=ORANGE); d.text((o+66, o+63), 'M', font=F(44), fill=BLANC, anchor='mm'); d.text((o+118, o+61), 'Message après la commande', font=F(40), fill=NUIT, anchor='lm'); T = [n[:k] for n in noms]; t = 74; L = max(F(t).getlength(n) for n in noms)+80
    x1 = o+w-34; y0 = o+116; H = 76*len(noms)+34; d.rounded_rectangle((x1-max(L, 250), y0, x1, y0+H), 40, (20, 106, 255, 255))
    for i, n in enumerate(T): d.text((x1-40, y0+17+76*(i+.5)+4), n+('|' if k < max(map(len, noms)) and i == 0 else ''), font=F(t), fill=BLANC, anchor='rm')
    return im
def jetons(p):
    """Mots affichés = texte exact du script, ponctuation comprise, avec l'heure de chaque mot."""
    t = p['texte']; pos = []; c = 0
    for d, l, m in p['mots']: m = m.rstrip('.'); i = t.index(m, c); pos.append((i, d)); c = i+len(m)
    return [(t[i:(pos[k+1][0] if k+1 < len(pos) else len(t))].strip(), d) for k, (i, d) in enumerate(pos)]
def groupes(p, maxi=25):
    G = [[]]
    for m, d in jetons(p):
        n = len(' '.join(x for x, _ in G[-1]+[(m, d)]))
        if G[-1] and (n > maxi or re.search(r'[.,?:]$', G[-1][-1][0]) and n > 14): G.append([])
        G[-1].append((m, d))
    if len(G) > 1 and len(G[-1]) == 1 and len(G[-2]) > 2: G[-1].insert(0, G[-2].pop())
    return G
def h(t): return f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(round(t%1*1000))%1000:03d}'
rng = np.random.default_rng(7)
def bruit(nom):
    """Bruitages fabriqués ici par calcul : aucun son repris ailleurs."""
    if nom == 'souffle':
        n = int(.34*SR); t = np.arange(n)/SR; x = np.fft.rfft(rng.normal(size=n)); f = np.fft.rfftfreq(n, 1/SR); a = np.fft.irfft(x*np.exp(-((np.log(f+1)-np.log(700))/.55)**2), n); b = np.fft.irfft(x*np.exp(-((np.log(f+1)-np.log(2600))/.5)**2), n); q = t/t[-1]; y = (a/abs(a).max()*(1-q)+b/abs(b).max()*q)*np.sin(np.pi*q)**2; return y*.42
    if nom == 'clac': t = np.arange(int(.16*SR))/SR; return (np.sin(2*np.pi*(190+240*np.exp(-t*70))*t)*np.exp(-t*34)*.9+sum(np.sin(2*np.pi*f*t)*np.exp(-t*k)*g for f, k, g in ((1850, 95, .35), (3120, 130, .25), (4700, 190, .14)))+rng.normal(size=len(t))*np.exp(-t*420)*.3)*.62
    if nom == 'pop': t = np.arange(int(.12*SR))/SR; return np.sin(2*np.pi*np.cumsum(330+520*(1-np.exp(-t*38)))/SR)*np.exp(-t*36)*np.minimum(1, t*900)*.5
    t = np.arange(int(.035*SR))/SR; return (rng.normal(size=len(t))*.4+np.sin(2*np.pi*2300*t)*.5)*np.exp(-t*170)*.4
def lufs(f): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]; return [float(x) for x in re.findall(r'(?:I|Peak):\s+(-?[\d.]+)', e)]
for n in sys.argv[1:] or list(C.PUBS):
    s = C.PUBS[n](); O = f'{D}/donnees/textes-{n}'; os.makedirs(O, exist_ok=True); [os.remove(f'{O}/{x}') for x in os.listdir(O) if x.endswith('.png')]; M = []; srt = []
    def pose(im, t0, t1, x, y, pop=1): f = f'{len(M):03d}.png'; im.save(f'{O}/{f}'); M.append(dict(png=f, t0=round(t0, 3), t1=round(t1, 3), x=x, y=y, l=im.width, h=im.height, pop=pop))
    pose(pastille([[('Contenu promotionnel · images 3D et voix générées par IA', NUIT)]], 30, (255, 255, 255, 225), (22, 6), ombre=False), 0, s.T, 500, 172, 0); pose(titre(*s.d['accroche']), 0, s.fin(0)+.02, 520, 350, 2)
    for p, suiv in zip(s.d['phrases'], s.d['phrases'][1:]+[None]):
        G = groupes(p)
        for i, g in enumerate(G):
            fin = G[i+1][0][1] if i+1 < len(G) else min(p['fin']+.12, suiv['debut'] if suiv else s.T); srt.append((g[0][1], fin, ' '.join(m for m, _ in g))); taille = 68
            while F(taille).getlength(srt[-1][2]) > 790: taille -= 2
            for k, (m, d) in enumerate(g): pose(pastille([[(x, ORANGE if j == k else NUIT) for j, (x, _) in enumerate(g)]], taille), d-.02 if k else d-.05, (g[k+1][1]-.02) if k+1 < len(g) else fin-(.05 if i+1 < len(G) else 0), 500, 1500, 1 if k == 0 else 0)
    for c in s.cartes:
        a = (c['t0'], c['t1'], c['x'], c['y'])
        if c['nature'] == 'prix': pose(pile(pastille([[(c['texte'], BLANC)]], 168, ORANGE, (52, 6), 60, inter=.98), pastille([[(c['sous'], NUIT)]], 54, marge=(34, 8)), recouvre=72), *a, 2)
        elif c['nature'] == 'style': pose(pastille([[(c['texte'], NUIT)]], 150, None, (20, 0), ombre=False), *a, 2)
        elif c['nature'] == 'badge': q = pastille([[(c['texte'], BLANC)]], 100, NUIT, (46, 8)); pose(pile(q, pastille([[(c['sous'], NUIT)]], 48, marge=(32, 8)), recouvre=70) if c.get('sous') else q, *a, 2)
        elif c['nature'] == 'message':
            L = max(map(len, c['texte'])); t = [c['t0']]+[c['t0']+.2+.06*j for j in range(L)]+[c['t1']]
            for k in range(L+1): pose(message(c['texte'], k), t[k], t[k+1], c['x'], c['y'], 1 if k == 0 else 0)
    json.dump(M, open(f'{O}/liste.json', 'w'), indent=0); open(f"{D}/../{n}-{s.d['nom']}.srt", 'w', encoding='utf-8').write('\n'.join(f'{i}\n{h(a)} --> {h(b)}\n{t}\n' for i, (a, b, t) in enumerate(srt, 1)))
    v = np.frombuffer(wave.open(f'{D}/donnees/voix-{n}.wav').readframes(10**9), np.int16)/32768; v = v*.35/np.sqrt((v[abs(v) > .02]**2).mean())*.5; N = round(s.T*SR); x = np.zeros(N); x[:min(N, len(v))] = v[:N]; e = np.zeros(N)
    for t, nom, g in s.sons: b = bruit(nom)*g; i = max(0, round((t-(.12 if nom == 'souffle' else 0))*SR)); b = b[:N-i]; e[i:i+len(b)] += b
    y = x+e*.42; f = f'{D}/donnees/son-{n}.wav'
    def ecrit(y):
        with wave.open(f, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.repeat(np.clip(y, -1, 1), 2)*32767).astype(np.int16).tobytes())
    from numpy import tanh
    g = 1.
    for _ in range(4): z = y*g; z = np.where(abs(z) > .6, np.sign(z)*(.6+.22*tanh((abs(z)-.6)/.22)), z); ecrit(z); I = lufs(f); g *= 10**((-14-I[0])/20)
    print(n, s.T, 's', len(M), 'textes', len(srt), 'sous-titres, volume', I)
