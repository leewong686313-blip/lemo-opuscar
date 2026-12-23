# Blender pour SocialAI

- Installer : `python3 -m venv /root/bpy-env && /root/bpy-env/bin/pip install bpy==5.3.1`
- Aperçu : `/root/bpy-env/bin/python production/<compte>/<paquet>/scene_cle.py apercu` (dossier `apercu/`, ou `APERCU_DIR`)
- Image clé : même commande sans `apercu` ; écrit `image_cle.png` (720 px de large) et `image_cle.blend` dans le paquet (le .blend n’est pas versionné, le script le recrée).
- `commun.py` : matières, formes, texte 3D, lumières, caméra, rendu. Police : Baloo 2 (licence OFL, jointe).
