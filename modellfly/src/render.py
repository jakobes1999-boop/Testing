import sys, numpy as np, trimesh, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
m = trimesh.load(sys.argv[1]); fig = plt.figure(figsize=(14, 9))
L = np.array([.3, -.5, .8]); L /= np.linalg.norm(L)
for i, (e, a) in enumerate([(28, 215), (90, -90), (0, -90), (12, 180)]):
    ax = fig.add_subplot(2, 2, i + 1, projection="3d", proj_type="ortho")
    s = .25 + .7 * np.clip(m.face_normals @ L, 0, 1); 
    ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=np.stack([s*.75, s*.8, s*.9], -1), linewidths=0))
    ax.set_xlim(0, 960); ax.set_ylim(-480, 480); ax.set_zlim(-480, 480); ax.set_box_aspect((1, 1, 1), zoom=1.45); ax.view_init(e, a); ax.axis("off")
plt.subplots_adjust(0, 0, 1, 1, 0, 0); plt.savefig(sys.argv[2], dpi=130)
