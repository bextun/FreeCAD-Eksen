"""Colours and first settings as plain data. No FreeCAD import: the launcher reads this file as well."""

DARK = dict(
    bg="#0E1012", bar="#1A1D20", pan="#F21A1D20", fld="#25292D", ln="#2F3438", tx="#F2F4F5", mu="#A6AEB4", hov="#2A2F33",
    acc="#F2F4F5", acct="#0E1012", sel="#343A3F", vp0="#1C2023", vp1="#0E1012", focus="#4C97FF", bad="#FF6F61", good="#35C9A3",
    warn="#FFC93D", shade="#000000", press="#3A4147", ax="#FF4157", ay="#5DBB1C", az="#3B8CFF")      # the three axes: red, green, blue
LIGHT = dict(
    bg="#F3F3F1", bar="#FFFFFF", pan="#F7FFFFFF", fld="#F1F1EE", ln="#E1E1DC", tx="#17191A", mu="#5E6466", hov="#F0F0EC",
    acc="#17191A", acct="#FFFFFF", sel="#E4E4DF", vp0="#FBFBFA", vp1="#E8E8E4", focus="#2F7DF0", bad="#D8402F", good="#17A683",
    warn="#B37F08", shade="#20241F", press="#DADAD4", ax="#F0283F", ay="#3F9E0A", az="#1F74F5")
# What a command does to the material: neutral, adds, cuts, changes, helps.
SEMANTIC = {
    True: dict(n=("#D5DCE6", "#9EA9B8", "#717D8D"), add=("#9CCBFF", "#4C97FF", "#2B6CD4"), cut=("#FFB3A8", "#FF6F61", "#CF4437"),
               mod=("#FFE59A", "#FFC93D", "#D39A12"), ref=("#94EBD3", "#35C9A3", "#1C9477"), ln=("#C3CBD6",)),
    False: dict(n=("#E9EDF2", "#BCC6D2", "#8E9AAA"), add=("#8CBEFF", "#2F7DF0", "#1C58B8"), cut=("#FFA79B", "#EE5344", "#B33327"),
                mod=("#FFDD7A", "#F2B41C", "#B37F08"), ref=("#7FDCC2", "#17A683", "#0D7359"), ln=("#4A5665",))}
# The arrows one pulls on the model: as it lies there, and in the hand.
HANDLE = {True: ("#FF8A2B", "#FFC65C"), False: ("#F26A0A", "#B84700")}


def packed(color):
    """#RRGGBB or #RRGGBBAA as the number FreeCAD keeps."""
    c = color.lstrip("#")
    return int(c if len(c) == 8 else c + "FF", 16)


def view_colors(dark):
    """Colours inside the 3D view, the sketcher and the drawing pages: {group: {name: colour}}."""
    c, k = (DARK if dark else LIGHT), SEMANTIC[dark]
    ink, blue, yellow, green, red = c["tx"], k["add"][1], k["mod"][1 if dark else 2], k["ref"][1], k["cut"][1]
    line = "#6CAEFF" if dark else "#1F66DB"
    return {
        "View": {
            "BackgroundColor": c["vp1"], "BackgroundColor2": c["vp0"], "BackgroundColor3": c["vp1"],
            "DefaultShapeColor": BODY, "DefaultShapeLineColor": EDGE, "DefaultShapeVertexColor": EDGE,
            "HighlightColor": "#8EC3FF" if dark else "#6BA6FF", "SelectionColor": blue,
            "AnnotationTextColor": ink, "AxisLetterColor": c["mu"], "BoundingBoxColor": c["mu"], "CbLabelColor": ink,
            # sketches, the way Fusion shows them: blue still moves, black (white) is fixed
            "SketchEdgeColor": line, "SketchVertexColor": line, "EditedEdgeColor": line, "EditedVertexColor": line, "CreateLineColor": line,
            "FullyConstrainedColor": ink, "FullyConstraintElementColor": ink, "ConstructionColor": yellow, "FullyConstraintConstructionElementColor": yellow,
            "FullyConstraintConstructionPointColor": yellow, "InternalAlignedGeoColor": yellow, "FullyConstraintInternalAlignmentColor": yellow,
            "ExternalColor": green, "InvalidSketchColor": red, "ConstrainedIcoColor": yellow, "ConstrainedDimColor": ink,
            "NonDrivingConstrDimColor": c["mu"], "ExprBasedConstrDimColor": green, "DeactivatedConstrDimColor": c["ln"],
            "CursorCrosshairColor": ink, "CursorTextColor": ink},
        "Mod/Sketcher/General": {"SketchFaceColor": blue + "2E", "GridLineColor": c["ln"], "GridDivLineColor": "#454C52" if dark else "#C4C4BE"},
        "Mod/PartDesign": {"DefaultDatumLineColor": green, "DefaultDatumColor": green + "B4"},
        "Mod/Measure/Appearance": {"DefaultLineColor": ink, "DefaultTextColor": ink, "DefaultTextBackgroundColor": c["bar"]},
        "Mod/TechDraw/Colors": {"Background": c["vp1"], "PreSelectColor": "#8EC3FF", "SelectColor": blue, "LightTextColor": c["mu"]},
        "Mod/CAM": {"DefaultNormalPathColor": green, "DefaultRapidPathColor": red, "DefaultHighlightPathColor": yellow},
        "TreeView": {"TreeActiveColor": green, "TreeEditColor": blue},
        "OutputWindow": {"colorText": ink, "colorError": red, "colorWarning": yellow, "colorLogging": c["mu"]},
        "Themes": {"ThemeAccentColor1": c["focus"]},
    }


# One body colour for both themes, so that a file looks the same wherever it is opened.
BODY, EDGE = "#A9B4C2", "#1B2027"

# What a new profile starts with. {group: {name: value}}; the type of the value is the type of the setting.
FIRST = {
    "Mod/Eksen": {"Layout": "freecad"},      # people choose at the first start; until then the keys are those of FreeCAD
    "General": {"AutoloadModule": "PartDesignWorkbench", "ShowSplasher": True},
    "Mod/Start": {"ShowOnStartup": False, "FirstStart2024": False, "CloseStart": True},
    "MainWindow": {"QtStyle": "FreeCAD", "StatusBar": False, "TiledBackground": False, "OverlayActiveStyleSheet": ""},
    "View": {"NavigationStyle": "Gui::CADNavigationStyle", "OrbitStyle": 0, "ShowNaviCube": False, "CornerCoordSystem": False,
             "Gradient": False, "RadialGradient": True, "Simple": False, "UseNavigationAnimations": True, "ZoomAtCursor": True,
             "AntiAliasing": 3,      # edges without steps (4x); FreeCAD leaves it off
             "DefaultShapeLineWidth": 2, "DefaultShapePointSize": 3, "ShowRotationCenter": False, "MarkerSize": 7},
    "Mod/PartDesign": {"SwitchToTask": True},
    "Mod/Assembly": {"GroundFirstPart": 1},     # the first part stays where it is; no question
    "Mod/Part/STEP": {"VisibleImportDialog": False, "VisibleExportDialog": False},     # no questions; still to be found in FreeCAD's settings
    "Mod/Sketcher": {"ShowGrid": True, "AutoRecompute": False},
    "RecentFiles": {"RecentFiles": 12},
    "Document": {"CreateBackupFiles": True, "MaxUndoSize": 50, "SaveThumbnail": True, "ThumbnailSize": 512, "DuplicateLabels": False},
    "DockWindows": {"ComboView": True},
    "TreeView": {"SyncSelection": True},
}
# Bars and panels of the classic window that Eksen replaces. {group under BaseApp: {name: value}}
CLASSIC_OFF = {
    "Preferences/NotificationArea": {"NotificationAreaEnabled": False, "NonIntrusiveNotificationsEnabled": False},     # a black box over our header; voice.py says what matters
    "MainWindow/DockWindows": {n: False for n in ("Std_ReportView", "Std_SelectionView", "Std_ComboView", "Std_TaskView", "Std_PythonView", "Std_TreeView", "Std_PropertyView")},
    # FreeCAD lays its task panel over the model unless told otherwise; ours sits in a card
    **{f"MainWindow/DockWindows/Overlay{side}": {"Widgets": ","} for side in ("Left", "Right", "Top", "Bottom")},
}


def borrowed():
    """What Eksen changes in FreeCAD's settings by itself: the look, the window, its way with the mouse. In somebody's own FreeCAD this is only
    borrowed (guest.py). Everything else, like units, language, recent files or how a design is saved, belongs to both.
    {group under BaseApp: the names, or None for all that is in it}"""
    out = {"MainWindow": None, "Preferences/MainWindow": None, "Preferences/DockWindows": None,
           "Preferences/General": {"AutoloadModule", "LastModule", "ShowTaskWatcher"},
           "Preferences/NotificationArea": set(CLASSIC_OFF["Preferences/NotificationArea"]),
           "Preferences/View": {"InvertZoom", "PickRadius", "Perspective", "Orthographic"},
           "Preferences/TreeView": {"ColumnSize1", "ColumnSize2", "ColumnSize3"},
           "Preferences/Editor": {"Text"}, "Preferences/OutputWindow": {"colorText"}}        # FreeCAD's consoles write the colour of the style down when it changes
    for group in ("Mod/Start", "View", "Mod/PartDesign", "Mod/Assembly", "Mod/Part/STEP", "Mod/Sketcher", "TreeView"):
        out.setdefault("Preferences/" + group, set()).update(FIRST[group])
    for group, colors in view_colors(True).items():
        out.setdefault("Preferences/" + group, set()).update(colors)
    return out


# The habits of a person that Eksen takes over in their own FreeCAD, instead of what FIRST says.
HABITS = {"Preferences/View": ("NavigationStyle", "OrbitStyle", "InvertZoom", "ZoomAtCursor", "UseNavigationAnimations"), "Preferences/MainWindow": ("Geometry", "Maximized")}
