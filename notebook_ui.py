"""Standard ipywidgets controls for Colab and local Jupyter."""
import ipywidgets as widgets
import html
from pathlib import Path
from IPython.display import display, HTML, clear_output, FileLink
from core import Parameters, PRESETS, simulate, load_settings
from presentation import show_replay, save_experiment


def launch_workspace(template, starter_results):
    fields={}
    def slider(key,title,value,low,high,step,note):
        control=widgets.FloatSlider(value=value,min=low,max=high,step=step,
                    description=title,continuous_update=False,
                    style={"description_width":"150px"},layout=widgets.Layout(width="95%"))
        fields[key]=control
        return widgets.VBox([control,widgets.HTML('<small style="color:#687080;margin-left:155px">'+note+'</small>')])
    preset=widgets.Dropdown(options=list(PRESETS),value="Gentle flapping",description="Start with",
                           style={"description_width":"150px"},layout=widgets.Layout(width="95%"))
    mode=widgets.ToggleButtons(options=[("Driven flapping","driven"),("Release & decay","free")],
                               description="Experiment",style={"description_width":"150px"})
    basics=[slider("drive_hz","Driving frequency (Hz)",.85,.1,3,.05,"How often the external input repeats; not the natural frequency."),
            slider("drive_accel","Driving strength",16,0,30,.5,"Normalized angular acceleration in rad/s². Larger values can exceed the display range."),
            slider("damping","Damping ratio ζ",.18,0,1.5,.01,"0: no damping · below 1: oscillatory return · 1: critical · above 1: slow return."),
            slider("duration_s","Duration (s)",8,2,12,.5,"Calculation window. Playback speed changes viewing time only.")]
    advanced=[slider("natural_hz","Natural frequency (Hz)",1.2,.3,3,.05,"Frequency of the undamped natural model; changes the restoring coefficient."),
              slider("initial_angle_deg","Initial angle (deg)",0,-60,60,1,"The wing angle at time zero. Positive angles lift both wings."),
              slider("initial_speed_deg_s","Initial speed (deg/s)",0,-180,180,5,"Starting angular speed, not forward flight speed."),
              slider("wingspan","Visual wingspan",3,1.5,4,.1,"Geometry scale only, in model units. Does not change the oscillator.")]
    advanced_box=widgets.Accordion(children=[widgets.VBox(advanced)],selected_index=None)
    advanced_box.set_title(0,"Advanced inputs & geometry")
    calculate=widgets.Button(description="Calculate simulation",button_style="primary",icon="play",
                             layout=widgets.Layout(width="200px"))
    export=widgets.Dropdown(options=[("Offline replay (.html)","html"),("Calculated data (.csv)","csv"),
                    ("Reproducible settings (.json)","json"),("Result image (.png)","png")],description="Download")
    download=widgets.Button(description="Download last result",icon="download")
    upload=widgets.FileUpload(accept=".json",multiple=False,description="Load settings JSON")
    status=widgets.HTML();output=widgets.Output();messages=widgets.Output()
    state={"result":starter_results[0],"updating":False,"pending":False}
    def pending(change=None):
        if state["updating"]:return
        state["pending"]=True
        status.value='<p style="color:#8b5d15">Changes pending. Press Calculate. The viewer and downloads still show the last calculated result.</p>'
    def mode_changed(change=None):
        for name in ["drive_hz","drive_accel"]:fields[name].disabled=mode.value=="free"
        pending()
    def apply(p):
        state["updating"]=True
        try:
            mode.value=p.mode
            for name,control in fields.items():control.value=getattr(p,name)
            for name in ["drive_hz","drive_accel"]:fields[name].disabled=p.mode=="free"
        finally:state["updating"]=False
        pending()
    def choose(change):apply(PRESETS[change["new"]])
    def compute(button=None):
        calculate.disabled=True;status.value='<p>Calculating and checking the response…</p>'
        try:
            p=Parameters(mode=mode.value,**{name:c.value for name,c in fields.items()})
            r=simulate(p,"Custom experiment")
            if r["reference_error_deg"]>1e-5:
                raise ValueError("The independent accuracy check exceeded its tolerance.")
            state.update(result=r,pending=False)
            with output:
                clear_output(wait=True)
                show_replay([r],template)
            status.value=f'<p style="color:#246b58">Calculated. Peak |angle|: {r["peak_angle_deg"]:.2f}°. Maximum reference difference: {r["reference_error_deg"]:.2e}°. Viewer and downloads use this result.</p>'
        except (ValueError,TypeError) as e:
            status.value='<p style="color:#a34a25">'+html.escape(str(e))+' Previous result retained.</p>'
        finally:calculate.disabled=False
    def get_download(button=None):
        download.disabled=True
        try:
            paths=save_experiment(state["result"],Path.cwd()/"aeromath_exports",template)
            path=paths[export.value]
            with messages:
                clear_output(wait=True)
                try:
                    from google.colab import files
                    files.download(str(path))
                except ImportError:
                    display(FileLink(str(path.relative_to(Path.cwd()))))
                if state["pending"]:print("Downloaded the last calculated result; pending edits are not included.")
        except Exception as e:
            with messages:print("Export could not be saved:",e)
        finally:download.disabled=False
    def imported(change):
        if not upload.value:return
        try:
            item=upload.value[0] if isinstance(upload.value,(tuple,list)) else next(iter(upload.value.values()))
            p=load_settings(bytes(item["content"]).decode("utf-8"))
            apply(p)
            status.value='<p>Settings loaded. Press Calculate to create the new experiment.</p>'
        except (ValueError,TypeError,KeyError,UnicodeDecodeError) as e:
            status.value='<p style="color:#a34a25">Could not load settings: '+html.escape(str(e))+'</p>'
    for control in fields.values():control.observe(pending,names="value")
    mode.observe(mode_changed,names="value");preset.observe(choose,names="value")
    calculate.on_click(compute);download.on_click(get_download);upload.observe(imported,names="value")
    status.value='<p>Ready. Explore the six calculated presets below, or adjust inputs and press Calculate.</p>'
    display(widgets.VBox([widgets.HTML('<h3>Make an experiment</h3><p>1. Choose a preset → 2. Adjust inputs → 3. Calculate → 4. Play and inspect</p>'),
                preset,mode,*basics,advanced_box,widgets.HBox([calculate,upload]),status,
                widgets.HBox([export,download]),messages,output]))
    with output:show_replay(starter_results,template)
    return {"fields":fields,"preset":preset,"mode":mode,"state":state,"calculate":compute,
            "status":status,"download":get_download,"export":export,"upload":upload}
