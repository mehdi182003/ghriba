"""Writes Godot import settings next to every generated file (compression, mipmaps, loops)."""
import glob, os
def put(f, importer, typ, params):
    if not os.path.exists(f + ".import"):
        open(f + ".import", "w").write('[remap]\n\nimporter="%s"\ntype="%s"\n\n[deps]\n\n[params]\n\n%s\n' % (importer, typ, "\n".join("%s=%s" % kv for kv in params.items())))
for f in glob.glob("game/assets/textures/*.webp"):
    n = f.endswith("_normal.webp")
    put(f, "texture", "CompressedTexture2D", {"compress/mode": 2, "compress/high_quality": "true", "compress/normal_map": 1 if n else 2, "mipmaps/generate": "true", "detect_3d/compress_to": 0})
for f in glob.glob("game/assets/lightmaps/*.exr"):
    put(f, "texture", "CompressedTexture2D", {"compress/mode": 3, "mipmaps/generate": "false", "detect_3d/compress_to": 0})
for f in glob.glob("game/assets/audio/*.ogg"):
    put(f, "oggvorbisstr", "AudioStreamOggVorbis", {"loop": "true" if "_boucle" in f else "false"})
