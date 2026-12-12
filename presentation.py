"""Notebook displays and offline exports, shared with the standalone source."""
import base64
import html
import json
from pathlib import Path
import numpy as np
from plotly.offline import get_plotlyjs
from core import csv_data, settings_json
from geometry import build_geometry, posed_vertices


def replay_html(results, template=None):
    if template is None:
        template = (Path(__file__).parent/"templates"/"replay.html").read_text(encoding="utf-8")
    enriched=[]
    for result in results:
        item=dict(result)
        item["geometry"]=build_geometry(result["parameters"]["wingspan"])
        enriched.append(item)
    payload=json.dumps(enriched,allow_nan=False,separators=(",", ":")).replace("</", "<\\/")
    return template.replace("/*__PLOTLY__*/",get_plotlyjs()).replace("__RUN_DATA__",payload)


def show_replay(results, template):
    from IPython.display import HTML, display
    src=html.escape(replay_html(results,template),quote=True)
    display(HTML('<iframe title="AeroMath interactive experiment" '
                 'sandbox="allow-scripts allow-downloads" '
                 'style="width:100%;height:1220px;border:0;border-radius:14px" '
                 'srcdoc="'+src+'"></iframe>'))


def static_figure(result):
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    from matplotlib.gridspec import GridSpec
    fig=plt.figure(figsize=(12,5.8),facecolor="#0d1220",layout="constrained")
    grid=GridSpec(2,2,figure=fig,width_ratios=[1,1.2])
    bat=fig.add_subplot(grid[:,0],projection="3d",facecolor="#0d1220")
    geo=build_geometry(result["parameters"]["wingspan"])
    # Choose the first peak to make the static geometry interpretable.
    index=int(np.argmax(np.abs(result["angle_deg"])))
    angle=np.deg2rad(result["angle_deg"][index])
    for mesh in geo["meshes"]:
        vertices=posed_vertices(mesh["vertices"],mesh["part"],angle,geo["hinge"])
        triangles=[vertices[face] for face in mesh["faces"]]
        bat.add_collection3d(Poly3DCollection(triangles,
                            facecolors=np.array(mesh["color"])/255,edgecolors="none"))
    lim=result["parameters"]["wingspan"]/2
    bat.set(xlim=(-lim,lim),ylim=(-lim,lim),zlim=(-lim,lim))
    bat.set_box_aspect([1,1,1]);bat.view_init(elev=22,azim=70);bat.set_axis_off()
    bat.set_title("AeroMath / "+result["label"],color="#eef0f8",loc="left",fontsize=14,pad=5)
    bat.text2D(0,.01,f"Pose at t = {result['time_s'][index]:.3f} s · body held fixed",
               transform=bat.transAxes,color="#adb6c9",fontsize=9)
    angle_ax=fig.add_subplot(grid[0,1],facecolor="#0d1220")
    phase_ax=fig.add_subplot(grid[1,1],facecolor="#0d1220")
    angle_ax.plot(result["time_s"],result["angle_deg"],color="#b6a1fa",lw=1.8,label="RK45")
    angle_ax.plot(result["time_s"],result["reference_angle_deg"],color="#a1dfcc",lw=1,
                  ls="--",label="Matrix reference")
    phase_ax.plot(result["angle_deg"],result["speed_deg_s"],color="#b6a1fa",lw=1.2)
    angle_ax.set(xlabel="Time (s)",ylabel="Wing angle (deg)",title="Angle over time")
    phase_ax.set(xlabel="Wing angle (deg)",ylabel="Angular speed (deg/s)",title="Phase trajectory")
    for ax in [angle_ax,phase_ax]:
        ax.tick_params(colors="#adb6c9",labelsize=8)
        ax.xaxis.label.set_color("#adb6c9");ax.yaxis.label.set_color("#adb6c9")
        ax.title.set_color("#eef0f8");ax.title.set_fontsize(11)
        for spine in ax.spines.values():spine.set_color("#384158")
        ax.grid(alpha=.16,color="#adb6c9")
    angle_ax.legend(facecolor="#111624",edgecolor="#384158",labelcolor="#eef0f8",fontsize=8)
    return fig


def save_experiment(result, directory, template):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    paths={"html":directory/"aeromath-replay.html", "csv":directory/"aeromath-data.csv",
           "json":directory/"aeromath-settings.json", "png":directory/"aeromath-result.png"}
    paths["html"].write_text(replay_html([result],template),encoding="utf-8")
    paths["csv"].write_text(csv_data(result),encoding="utf-8")
    paths["json"].write_text(settings_json(result),encoding="utf-8")
    fig=static_figure(result);fig.savefig(paths["png"],dpi=160,facecolor=fig.get_facecolor())
    import matplotlib.pyplot as plt
    plt.close(fig)
    return paths
