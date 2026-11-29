"""Develop Jonas De Ro CR2 files (half-size, camera WB), dump EXIF; extract un-squeezed left-eye frames from the satellite video."""
import zipfile, io, json, os, subprocess, numpy as np, cv2, rawpy, exifread
import os; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
z = zipfile.ZipFile(f'{B}/provenance/jonas_raw.bin'); exif = {}
os.makedirs(f'{B}/stock/raw_dev', exist_ok=True)
for info in z.infolist():
    data = z.read(info)
    tags = exifread.process_file(io.BytesIO(data), details=False)
    exif[info.filename] = {k: str(v) for k, v in tags.items() if any(s in k for s in ('DateTime', 'Model', 'Serial', 'Make', 'Exposure', 'FNumber', 'Focal', 'Software', 'Owner', 'ISO'))}
    exif[info.filename]['zip_entry_time'] = str(info.date_time)
    with rawpy.imread(io.BytesIO(data)) as raw:
        rgb = raw.postprocess(half_size=True, use_camera_wb=True, no_auto_bright=False, output_bps=8)
    cv2.imwrite(f'{B}/stock/raw_dev/{info.filename[:-4]}.jpg', cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(info.filename, rgb.shape, exif[info.filename].get('EXIF DateTimeOriginal'), exif[info.filename].get('Image Model'))
json.dump(exif, open(f'{B}/provenance/cr2_exif.json', 'w'), indent=1)
# video frames: left eye, crop 590x690 at x=26, stretched x2 horizontally (SBS half-width squeeze undone)
src = ROOT + '/footage/gd_sat_5Ok1A1fSzxY.mp4'
os.makedirs(f'{B}/frames', exist_ok=True)
for t in (0, 300, 600, 900, 1200, 1400):
    f = f'{B}/frames/sat_f{t:04d}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f'select=eq(n\\,{t}),crop=590:690:26:0,scale=1180:690:flags=bicubic', '-frames:v', '1', f], check=True)
