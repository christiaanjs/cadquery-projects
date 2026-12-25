"""PyVista (offscreen) previews and result plots."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pyvista as pv

pv.OFF_SCREEN = True

VIEWS = {  # name -> (view direction from the object toward the camera, up vector)
    "iso": (np.array([-1.0, -1.1, 0.5]), (0, 0, 1)),
    "side": (np.array([0.0, -1.0, 0.0]), (0, 0, 1)),  # looking from the right side (-Y) toward +Y
    "front": (np.array([1.0, 0.0, 0.0]), (0, 0, 1)),
    "back": (np.array([-1.0, 0.0, 0.0]), (0, 0, 1)),
}


def tess_to_polydata(shape, tol=0.15) -> pv.PolyData:
    verts, tris = shape.tessellate(tol, 0.2)
    pts = np.array([[v.x, v.y, v.z] for v in verts])
    faces = np.hstack([np.full((len(tris), 1), 3), np.array(tris)]).ravel()
    return pv.PolyData(pts, faces)


def _camera(plotter, mesh_bounds, view):
    d, up = VIEWS[view]
    plotter.view_vector(tuple(d / np.linalg.norm(d)), viewup=up)
    plotter.reset_camera()
    plotter.camera.zoom(1.05)


def preview(cad, path, views=("iso",), show_welds=True, haz_width=None, title=None):
    """Render PNG(s); with several views the file name gets a _<view> suffix."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    poly = tess_to_polydata(cad.body)
    outs = []
    for view in views:
        pl = pv.Plotter(off_screen=True, window_size=(1000, 1400))
        pl.set_background("white")
        pl.add_mesh(poly, color="#b7bcc4", smooth_shading=True, specular=0.4)
        if show_welds:
            for pts in cad.welds.values():
                if len(pts) > 1:
                    pl.add_points(pts, color="#d62728", point_size=4, render_points_as_spheres=True)
        if title:
            pl.add_text(title, font_size=10, color="black")
        _camera(pl, poly.bounds, view)
        out = path if len(views) == 1 else path.with_name(f"{path.stem}_{view}{path.suffix}")
        pl.screenshot(str(out))
        pl.close()
        outs.append(out)
    return outs
