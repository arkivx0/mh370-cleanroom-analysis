"""Shared loader: satellite left eye (590x690 at x=26, SBS squeeze NOT undone), grayscale, all frames; unique-frame index."""
import os, subprocess, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
S = ROOT + '/footage/gd_sat_5Ok1A1fSzxY.mp4'
CACHE = ROOT + '/test7_trail/sat_left_gray.npy'
def load():
    if os.path.exists(CACHE): return np.load(CACHE, mmap_mode='r')
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', S, '-vf', 'crop=590:690:26:0', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    V = np.frombuffer(p, np.uint8).reshape(-1, 690, 590); np.save(CACHE, V); return np.load(CACHE, mmap_mode='r')
def unique(V, tau=0.1):
    d = np.array([np.abs(V[t].astype(np.int16) - V[t+1]).mean() for t in range(len(V)-1)])
    return np.concatenate([[0], np.where(d >= tau)[0] + 1])
