import os, re, traceback
import adsk.core, adsk.fusion
from . import ork, build

handlers = []
ID, PANEL = "orkBatchImport", "SolidScriptsAddinsPanel"

def safe(s):
    return re.sub(r"[^\w\- ]", "_", s).strip() or "part"

def convert(app, path, out):
    name, parts, warns = ork.parse(path)
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    try:  # newer Fusion 'Part' designs allow only one component
        design.designIntent = adsk.fusion.DesignIntentTypes.HybridDesignIntentType
    except Exception:
        pass
    warns += build.build(design, parts)
    stem = safe(os.path.splitext(os.path.basename(path))[0])
    stl = os.path.join(out, stem + "_stl")
    os.makedirs(stl, exist_ok=True)
    em = design.exportManager
    em.execute(em.createFusionArchiveExportOptions(os.path.join(out, stem + ".f3d")))
    for i, occ in enumerate(design.rootComponent.occurrences):
        target = os.path.join(stl, f"{i+1:02d}_{safe(occ.component.name)}.stl")
        em.execute(em.createSTLExportOptions(occ, target))
    return warns

class Execute(adsk.core.CommandEventHandler):
    def notify(self, args):
        app = adsk.core.Application.get()
        dlg = app.userInterface.createFolderDialog()
        dlg.title = "Folder containing .ork files"
        if dlg.showDialog() != adsk.core.DialogResults.DialogOK:
            return
        src = dlg.folder
        out = os.path.join(src, "fusion_export")
        os.makedirs(out, exist_ok=True)
        files = sorted(f for f in os.listdir(src) if f.lower().endswith(".ork"))
        log = []
        for f in files:
            try:
                warns = convert(app, os.path.join(src, f), out)
                log.append(f"OK {f}" + "".join(f"\n   - {w}" for w in warns))
            except Exception:
                log.append(f"FAILED {f}\n{traceback.format_exc()}")
        text = "\n".join(log) or "No .ork files found."
        with open(os.path.join(out, "report.txt"), "w", encoding="utf-8") as fh:
            fh.write(text)
        app.userInterface.messageBox(f"{len(files)} file(s) processed. See report.txt in:\n{out}")

class Created(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        h = Execute()
        args.command.execute.add(h)
        handlers.append(h)

def run(context):
    ui = adsk.core.Application.get().userInterface
    cmd = ui.commandDefinitions.itemById(ID) or ui.commandDefinitions.addButtonDefinition(
        ID, "Convert ORK folder", "Convert every .ork file in a folder")
    h = Created()
    cmd.commandCreated.add(h)
    handlers.append(h)
    ui.allToolbarPanels.itemById(PANEL).controls.addCommand(cmd)

def stop(context):
    ui = adsk.core.Application.get().userInterface
    for item in (ui.allToolbarPanels.itemById(PANEL).controls.itemById(ID),
                 ui.commandDefinitions.itemById(ID)):
        if item: item.deleteMe()
