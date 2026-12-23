"""Thème MORA pour MakerWorld : détoure les vraies photos et les pose toutes sur le même fond.
Utilisation : dépose les photos dans 02-photos-a-transformer/<annonce>/ puis lance  python outil/harmoniser.py
              une seule annonce :  python outil/harmoniser.py repose-the
Rien n'est publié. L'objet n'est ni redessiné, ni recolorié : seuls le fond, l'ombre et un petit réglage de lumière changent."""
import sys, os, json, csv, urllib.request, numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.dirname(ICI); R = json.load(open(os.path.join(ICI, 'reglages.json'), encoding='utf-8'))
URL = 'https://huggingface.co/onnx-community/BiRefNet-ONNX/resolve/main/onnx/model_fp16.onnx'; MOD = os.environ.get('MORA_MODELE', os.path.join(ICI, 'modele', 'birefnet_fp16.onnx')); _s = None

def session():
    global _s
    if _s is None:
        import onnxruntime as ort
        if not os.path.exists(MOD) or os.path.getsize(MOD) < 4e8:
            print('Premier lancement : téléchargement du détourage gratuit BiRefNet (490 Mo)...'); os.makedirs(os.path.dirname(MOD), exist_ok=True); urllib.request.urlretrieve(URL, MOD+'.tmp'); os.replace(MOD+'.tmp', MOD)
        o = ort.SessionOptions(); o.enable_cpu_mem_arena = False; o.enable_mem_pattern = False; o.log_severity_level = 3; dispo = ort.get_available_providers(); _s = ort.InferenceSession(MOD, o, providers=[p for p in ('CUDAExecutionProvider', 'DmlExecutionProvider', 'CPUExecutionProvider') if p in dispo])
    return _s

def boite(a, r): return nd.uniform_filter(a, 2*r+1, mode='nearest')
def guide(I, p, r, e):                                                             # filtre guidé : colle le masque aux vrais bords de la photo
    mI, mp = boite(I, r), boite(p, r); a = (boite(I*p, r)-mI*mp)/(boite(I*I, r)-mI*mI+e); b = mp-a*mI; return np.clip(boite(a, r)*I+boite(b, r), 0, 1)

def detourer(im):
    a = masque(im); m = a > .5                                                     # 2 passages : l'objet entier, puis de près pour les détails fins
    if m.sum() < .01*m.size: return a
    ys, xs = np.where(m); L, H = im.size; g = round(.07*max(xs.max()-xs.min(), ys.max()-ys.min())); b = (max(0, xs.min()-g), max(0, ys.min()-g), min(L, xs.max()+g), min(H, ys.max()+g))
    if (b[2]-b[0])*(b[3]-b[1]) > .85*L*H: return a
    z = np.zeros_like(a); z[b[1]:b[3], b[0]:b[2]] = masque(im.crop(b)); return z

def masque(im):
    x = (np.asarray(im.resize((1024, 1024), Image.LANCZOS), np.float32)/255-[.485, .456, .406])/[.229, .224, .225]; s = session(); e = s.get_inputs()[0]
    y = s.run(None, {e.name: x.transpose(2, 0, 1)[None].astype(np.float16 if '16' in e.type else np.float32)})[-1].astype(np.float32).squeeze()
    if y.min() < -.01 or y.max() > 1.01: y = 1/(1+np.exp(-y))
    brut = np.asarray(Image.fromarray(y).resize(im.size, Image.BICUBIC)).clip(0, 1); g = np.asarray(im.convert('L'), np.float32)/255; r = max(2, round(max(im.size)/700))
    fin = guide(g, brut, r, 1e-4); a = np.where((brut > .02) & (brut < .98), fin, brut); return np.clip((a-.06)/.88, 0, 1)

def nettoyer(rgb, a):                                                              # couleur des bords reprise dans l'objet : pas de halo de l'ancien fond
    sur = a > .97
    if not sur.any(): return rgb
    d, ix = nd.distance_transform_edt(~sur, return_indices=True); f = rgb[ix[0], ix[1]]; w = np.where(sur, 0, np.clip(d/1.5, 0, 1))[..., None]; return rgb*(1-w)+f*w

def controler(im, a):
    """Rejette au lieu de livrer du moche."""
    L, H = im.size; pb, av = [], []; m = a > .5; t = m.sum()
    if t < .02*m.size: return ['objet non trouvé ou trop petit'], av, a
    lab, n = nd.label(m); tail = nd.sum(m, lab, range(1, n+1)); gros = int(np.argmax(tail))+1; autres = [i+1 for i, v in enumerate(tail) if i+1 != gros and v > .004*t]
    if autres: pb.append(f'{len(autres)} morceau(x) séparé(s) de l\'objet : reste de fond ou objet coupé en deux')
    garde = nd.binary_dilation(np.isin(lab, [gros]+autres), iterations=4); a = np.where(garde, a, 0); b = max(2, L//400)
    for nom, z in (('gauche', m[:, :b]), ('droite', m[:, -b:]), ('haut', m[:b]), ('bas', m[-b:])):
        if z.any(-1).sum() > 6 and z.sum() > 12*b: pb.append(f'objet coupé par le bord {nom} de la photo')
    ys, xs = np.where(m); bord = {}
    for nom, l in (('gauche', m[:, xs.min():xs.min()+2]), ('droite', m[:, xs.max()-1:xs.max()+1])):  # coupe droite verticale : photo déjà rognée
        c = l.all(1); lab2, k = nd.label(c); lg = max(nd.sum(c, lab2, range(1, k+1))) if k else 0; bord[nom] = lg
        if lg > .07*(ys.max()-ys.min()): pb.append(f'coupe droite à {nom} : l\'objet semble rogné')
    flou = ((a > .1) & (a < .9)).sum()/max(1, (m ^ nd.binary_erosion(m)).sum())
    if flou > 6: pb.append(f'bords flous ou halo (indice {flou:.1f})')
    g = np.asarray(im.convert('L'), np.float32); z = nd.binary_erosion(m, iterations=6); e = max(ys.max()-ys.min(), xs.max()-xs.min()); net = float(nd.laplace(nd.gaussian_filter(g, 1))[z].std()) if z.any() else 0
    if e < R['taille_mini_px']: pb.append(f'objet trop petit : {e} px, il en faut {R["taille_mini_px"]}')
    if net < R['nettete_mini']: av.append(f'photo peu nette (indice {net:.1f}) : à regarder')
    return pb, av, a

def lumiere(rgb, a):                                                               # même gain sur R, V et B : la teinte réelle ne change pas
    l = rgb@[.2126, .7152, .0722]; v = l[a > .9]; p = np.percentile(v, 60)/255; g = np.clip((R['luminosite_cible']/max(p, .02))**.35, 1-R['reglage_lumiere_max'], 1+R['reglage_lumiere_max'])
    g = min(g, max(1., 252/max(1, np.percentile(rgb[a > .9].max(-1), 99.5)))) if g > 1 else g; return np.clip(rgb*g, 0, 255), g

def blanchir(rgb, a):
    """Objet blanc photographié sous une lampe colorée : on retire la couleur et la chute de lumière de la lampe, pas le relief ni les défauts de l'objet.
    Rend aussi le masque sans les restes de fond noir coincés entre deux branches."""
    lin = lambda v: np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4); srgb = lambda v: np.where(v <= .0031308, v*12.92, 1.055*np.clip(v, 1e-9, None)**(1/2.4)-.055)
    x = lin(rgb/255); v = x[a > .95]; l = v.mean(-1); c = np.median(v[(l > np.percentile(l, 40)) & (l < np.percentile(l, 90))], 0); y = x/c; det = y[..., :2].mean(-1, keepdims=True); y = np.where(x[..., 2:] > .93, det, .5*y+.5*det)      # canal bleu brûlé : le relief vient du rouge et du vert
    m = (a > .9).astype(float); g = y.mean(-1); s = max(a.shape)*R['lampe_rayon']; loc = nd.gaussian_filter(g*m, s)/np.maximum(nd.gaussian_filter(m, s), 1e-4); y = y/np.maximum(loc, .15)[..., None]**R['lampe_uniforme']
    k = y.mean(-1); a = a*np.clip((k-.22)/.2, 0, 1); n = lin(np.array(R['niveau_blanc'])); z = y*n; z = np.where(z > n, n+(1-n)*(1-np.exp(-(z-n)/(1-n))), z); return srgb(np.clip(z, 0, 1))*255, a

def fond(fmt):
    L, H = R['formats'][fmt]; F = Image.open(os.path.join(ICI, 'fond-4x3.png')).convert('RGB')
    if fmt == '3x4': F = F.crop((350, 0, 1250, 1200)).resize((L, H), Image.LANCZOS)
    return F

def logo(im):
    L, H = im.size; k = L/1600; e = 4; w, h = round(260*k)*e, round(90*k)*e; c = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(c); f = ImageFont.truetype(os.path.join(ICI, 'DejaVuSans-Bold.ttf'), 64*k*e)
    d.text((w-(35+0)*k*e-1*e*k, h-31*k*e), 'MORA', font=f, fill=(255, 255, 255, 255), stroke_width=round(3*k*e), stroke_fill=(94, 141, 186, 255), anchor='rs'); d.text((w-35*k*e-1*e*k, h-31*k*e), 'MORA', font=f, fill=(255, 255, 255, 255), anchor='rs')
    c = c.resize((w//e, h//e), Image.LANCZOS); im.paste(c, (L-w//e, H-h//e), c); return im

def composer(rgb, a, fmt, tour=0):
    if tour: rgb, a = np.rot90(rgb, tour//90), np.rot90(a, tour//90)
    F = fond(fmt); L, H = F.size; ys, xs = np.where(a > .04); O = Image.fromarray(np.dstack([rgb, a*255]).round().clip(0, 255).astype('uint8'), 'RGBA').crop((xs.min(), ys.min(), xs.max()+1, ys.max()+1))
    k = min(R['largeur_max'][fmt]*L/O.width, R['hauteur_max'][fmt]*H/O.height); w, h = round(O.width*k), round(O.height*k); pre = O.convert('RGBa').resize((w, h), Image.LANCZOS)
    O = pre.convert('RGBA'); x, y = (L-w)//2, round(R['sol']*H)-h; A = np.asarray(O)[..., 3]/255.; Y = np.arange(h)[:, None]
    # ombre : large et douce comme les références + trait de contact là où l'objet touche la table
    M = np.zeros((H, L)); X = np.arange(L)[None]; YY = np.arange(H)[:, None]; occ = np.where((A[int(h*.55):] > .5).any(0))[0]; g, d = (occ.min(), occ.max()) if len(occ) else (0, w)
    cx, rx, ry = x+(g+d)/2, max(40, (d-g)/2*.96), .026*H; M = np.clip(1.25-np.sqrt(((X-cx)/rx)**2+((YY-R['sol']*H+.004*H)/ry)**2), 0, 1); M = nd.gaussian_filter(M, (.007*H, .012*L))*.42
    bas = np.where((A > .5).any(0), h-1-np.argmax((A > .5)[::-1], 0), -1); T = np.zeros((H, L)); pied = np.where(bas > h*(1-R['zone_contact']))[0]
    for c in pied: q = y+bas[c]; f = 1-(h-1-bas[c])/(h*R['zone_contact']); T[max(0, q-3):min(H, q+round(.006*H)), x+c] = max(0, f)
    T = nd.gaussian_filter(T, (.0035*H, .006*L)); T = T/max(T.max(), 1e-6)*.55 if T.any() else T; S = 1-(1-M)*(1-T); B = np.asarray(F, float); S[:int(.67*H)] *= 0
    B = B*(1-S[..., None])+np.array([84, 56, 34.])*S[..., None]; F = Image.fromarray(B.round().clip(0, 255).astype('uint8')); F.paste(O, (x, y), O); return logo(F), (x, y, w, h)

def remplit(a):                                                                    # part du cadre 3:4 occupée : la photo la mieux remplie devient la couverture portrait
    ys, xs = np.where(a > .04); w, h = np.ptp(xs)+1, np.ptp(ys)+1; L, H = R['formats']['3x4']; k = min(R['largeur_max']['3x4']*L/w, R['hauteur_max']['3x4']*H/h); return w*h*k*k

def une(f, blanc=False, tour=0):
    im = ImageOps.exif_transpose(Image.open(f)).convert('RGB').rotate(tour, expand=True)
    if max(im.size) > 3200: im.thumbnail((3200, 3200), Image.LANCZOS)
    a = detourer(im); pb, av, a = controler(im, a); rgb = nettoyer(np.asarray(im, float), a) if not pb else None; g = 1
    if not pb and blanc: rgb, a = blanchir(rgb, a)
    elif not pb: rgb, g = lumiere(rgb, a)
    return im, rgb, a, pb, av, g

def textes(d, nom):
    open(os.path.join(d, nom+'-mention.txt'), 'w', encoding='utf-8').write('EN\nReal photos of the printed model. The background was removed and replaced. The object itself is unchanged.\n\nFR\nVraies photos du modèle imprimé. Le fond a été supprimé et remplacé. L\'objet est inchangé.\n')

def main():
    src = os.path.join(RAC, '02-photos-a-transformer'); out = os.path.join(RAC, '03-resultats'); os.makedirs(out, exist_ok=True); veut = sys.argv[1:]; lignes, cov = [], []
    for nom in sorted(d for d in os.listdir(src) if os.path.isdir(os.path.join(src, d))):
        if veut and nom not in veut: continue
        if any(b in nom.lower() for b in R['bloquees']): lignes.append([nom, '', 'BLOQUÉE', 'copyright : jamais traitée']); continue
        fs = sorted(f for f in os.listdir(os.path.join(src, nom)) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))); d = os.path.join(out, nom); bons = []; opt = R.get('annonces', {}).get(nom, {}); ordre = opt.get('ordre', []); fs.sort(key=lambda f: ordre.index(f) if f in ordre else 99); tours = opt.get('tour_paysage', {})
        for f in fs:
            im, rgb, a, pb, av, g = une(os.path.join(src, nom, f), opt.get('objet_blanc', False)); print(nom, f, 'REJETÉE' if pb else 'ok', '; '.join(pb+av)); lignes.append([nom, f, 'REJETÉE' if pb else 'ok', '; '.join(pb+av) or f'lumière x{g:.2f}'])
            if not pb: bons.append((f, rgb, a))
        if len(bons) < 3: lignes.append([nom, '', 'INCOMPLÈTE', f'{len(bons)} bonne(s) photo(s), il en faut 3'])
        if not bons: continue
        os.makedirs(d, exist_ok=True); textes(d, nom)
        for i, (f, rgb, a) in enumerate(bons):
            q = composer(rgb, a, '4x3', tours.get(f, 0))[0]; q.save(os.path.join(d, f'{nom}-galerie-{i+1:02d}.jpg'), quality=94, subsampling=0)
            if i == 0: q.save(os.path.join(d, f'{nom}-4x3.jpg'), quality=94, subsampling=0); _, r3, a3 = max(bons, key=lambda b: remplit(b[2])); p = composer(r3, a3, '3x4')[0]; p.save(os.path.join(d, f'{nom}-3x4.jpg'), quality=94, subsampling=0); cov.append((nom, q, p))
    if cov: planche(cov).save(os.path.join(out, 'planche-de-controle.jpg'), quality=92)
    with open(os.path.join(out, 'rapport.csv'), 'w', newline='', encoding='utf-8-sig') as h: c = csv.writer(h, delimiter=';'); c.writerow(['annonce', 'photo', 'état', 'détail']); c.writerows(lignes)
    if not lignes: print('Aucune photo : dépose-les dans 02-photos-a-transformer/<annonce>/')
    print('Terminé. Résultats :', out)

def planche(cov):
    f = ImageFont.truetype(os.path.join(ICI, 'DejaVuSans-Bold.ttf'), 22); S = Image.new('RGB', (20+3*560, 20+((len(cov)+2)//3)*480), 'white'); d = ImageDraw.Draw(S)
    for i, (n, q, p) in enumerate(cov): x, y = 20+(i % 3)*560, 20+(i//3)*480; S.paste(q.resize((300, 225)), (x, y)); S.paste(p.resize((225, 300)), (x+310, y)); S.paste(q.resize((120, 90)), (x, y+235)); d.text((x, y+345), n, font=f, fill='#222')
    return S
if __name__ == '__main__': main()
