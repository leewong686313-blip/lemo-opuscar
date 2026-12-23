"""Assemble images 3D + textes + son en MP4 H.264.  blender -b --factory-startup --python 4_montage.py -- 1 [--image 120 sortie.png]"""
import bpy, sys, os, json
D = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; n = A[0]; d = json.load(open(f'{D}/donnees/pub-{n}.json', encoding='utf-8')); N = d['images']; IM = os.environ.get('MORA_IMAGES', f'{D}/images/{n}'); T = f'{D}/donnees/textes-{n}'; UNE = '--image' in A
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, 100, 24; sc.frame_start, sc.frame_end = 1, N; sc.view_settings.view_transform = 'Standard'; se = sc.sequence_editor_create(); S = se.strips if hasattr(se, 'strips') else se.sequences; r.use_sequencer = True; r.use_compositing = False
F = [f'{i:04d}.jpg' for i in range(N)]; manque = [f for f in F if not os.path.exists(f'{IM}/{f}')]
if manque and not UNE: sys.exit(f'Il manque {len(manque)} images 3D ({manque[0]}...). Relance 3_rendu.py -- {n}')
if UNE: k = int(A[A.index('--image')+1]); v = S.new_image('3D', f'{IM}/{k:04d}.jpg', 1, k+1, fit_method='STRETCH')
else:
    v = S.new_image('3D', f'{IM}/{F[0]}', 1, 1, fit_method='STRETCH')
    for f in F[1:]: v.elements.append(f)
def duree(s, a, b):
    s.frame_final_start = a; s.frame_final_end = b
duree(v, *( (k+1, k+2) if UNE else (1, N+1)))
libre = {}; RES = [(0, .55), (2, 1.09), (4, .97), (6, 1.)]; FORT = [(0, .3), (3, 1.14), (6, .95), (8, 1.02), (10, 1.)]
for q in json.load(open(T+'/liste.json')):
    a, b = max(1, round(q['t0']*24)+1), min(N+1, round(q['t1']*24)+1)
    if b <= a: b = a+1
    c = next(c for c in range(2, 30) if libre.get(c, 0) <= a); libre[c] = b; s = S.new_image(q['png'], f"{T}/{q['png']}", c, a, fit_method='ORIGINAL'); duree(s, a, b); s.blend_type = 'ALPHA_OVER'; s.transform.offset_x = q['x']-540; s.transform.offset_y = 960-q['y']
    if q['pop'] and not (a == 1 and q['pop'] == 2):
        for t, e in (FORT if q['pop'] == 2 else RES):
            for p in ('scale_x', 'scale_y'): setattr(s.transform, p, e); s.transform.keyframe_insert(p, frame=a+t)
if UNE: sc.frame_set(k+1); r.image_settings.file_format = 'PNG'; r.filepath = os.path.abspath(A[A.index('--image')+2]); bpy.ops.render.render(write_still=True)
else:
    S.new_sound('son', f'{D}/donnees/son-{n}.wav', 1 if False else 31, 1); i = r.image_settings
    if hasattr(i, 'media_type'): i.media_type = 'VIDEO'
    i.file_format = 'FFMPEG'; f = r.ffmpeg; f.format = 'MPEG4'; f.codec = 'H264'; f.constant_rate_factor = 'HIGH'; f.ffmpeg_preset = 'GOOD'; f.gopsize = 24; f.audio_codec = 'AAC'; f.audio_bitrate = 192; sc.render.ffmpeg.audio_mixrate = 48000; O = os.path.normpath(f"{D}/../videos"); os.makedirs(O, exist_ok=True); r.use_file_extension = False; r.filepath = os.environ.get('MORA_SORTIE', f"{O}/{n}-{d['nom']}.mp4"); bpy.ops.render.render(animation=True); print('Vidéo :', r.filepath)
