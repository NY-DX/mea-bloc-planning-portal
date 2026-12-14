"""CURRENT POSITION button and read-only pop-up (field/value list) for EmployeeCurrentTable."""
import sys
sys.path.insert(0, sys.argv[1])
from pa_render import node, render, split_bfs
out = sys.argv[2]
GC, LBL = "GroupContainer@1.5.0", "Label@2.5.1"
VAR = "BrowseLayout_Vertical_ThreeTextVariant_ver5.0"

def write(prefix, nodes, target):
    for i, (t, lines) in enumerate(split_bfs(nodes, target), 1):
        fn = f"{out}/{prefix}-part{i:02d}-into-{t}.paste.yaml"
        open(fn, "w").write("\n".join(lines) + "\n")
        print(fn.split("/")[-1], len(lines), "lines")

btn = node("lblPsCurrentBtn", LBL, {"Align": "Align.Center", "BorderColor": "uiGold", "BorderThickness": "1",
    "Color": "uiGold", "FillPortions": "0", "FontWeight": "FontWeight.Bold", "Height": "36",
    "OnSelect": "Set(psShowCurrent, true)", "Size": "9", "Text": '"CURRENT POSITION"',
    "Visible": "!IsBlank(psCurrent)", "Width": "160"})
write("20e", [btn], "conPsTopBar")

def yn(f): return f'If(psCurrent.{f}, "Yes", "No")'
ITEMS = "Table(\n" + ",\n".join(f'    {{Field: "{a}", Val: Coalesce({b}, "—")}}' for a, b in [
    ("Biz / Corp", "psCurrent.EmploymentType.Value"), ("HR Code", "psCurrent.Division.Value"),
    ("Address Code", "psCurrent.AddressCode.Value"), ("Regional Grade", "psCurrent.RegionalGrade.Value"),
    ("Global Grade", "psCurrent.GlobalGrade.Value"), ("Promotion", yn("Promotion")),
    ("HQ Employment", yn("HQEmployment")), ("Resignation", yn("Resignation")), ("Succession", yn("Succession")),
    ("On Mobility", yn("Mobility")), ("Mobility Region", "psCurrent.MobilityRegion.Value"),
    ("Mobility Address Code", "psCurrent.MobilityAC.Value"), ("Remark", "psCurrent.Remark"),
    ("Last Updated", "Text(psCurrent.'Last Updated', \"dd mmm yyyy\")")]) + "\n)"
fields = node("galPsCurFields", "Gallery@2.15.0", {"AlignInContainer": "AlignInContainer.Stretch", "BorderThickness": "0",
    "FillPortions": "1", "Items": ITEMS, "TemplateSize": "30"}, [
    node("lblPsCurField", LBL, {"Color": "uiMuted", "FontWeight": "FontWeight.Semibold", "Height": "28", "Size": "9",
        "Text": "Upper(ThisItem.Field)", "Width": "200", "X": "0", "Y": "1"}),
    node("lblPsCurVal", LBL, {"Color": "uiInk", "FontWeight": "FontWeight.Semibold", "Height": "28", "Size": "11",
        "Text": "ThisItem.Val", "Width": "Parent.TemplateWidth - 210", "X": "210", "Y": "1"}),
], VAR)
panel = node("conPsCurPanel", GC, {"DropShadow": "DropShadow.Bold", "Fill": "uiBg", "FillPortions": "0", "Height": "600",
    "LayoutDirection": "LayoutDirection.Vertical", "LayoutGap": "8", "PaddingBottom": "20", "PaddingLeft": "28",
    "PaddingRight": "28", "PaddingTop": "20", "Width": "560"}, [
    node("lblPsCurTitle", LBL, {"AlignInContainer": "AlignInContainer.Stretch", "Color": "uiGold", "FillPortions": "0",
        "FontWeight": "FontWeight.Bold", "Height": "30", "Size": "16", "Text": '"CURRENT POSITION"'}),
    node("lblPsCurWho", LBL, {"AlignInContainer": "AlignInContainer.Stretch", "Color": "uiMuted", "FillPortions": "0",
        "Height": "22", "Size": "10",
        "Text": 'psSelected.FullName & "  ·  " & psSelected.EmployeeNo & "  ·  read-only, from EmployeeCurrentTable"'}),
    fields,
    node("lblPsCurClose", LBL, {"Align": "Align.Center", "AlignInContainer": "AlignInContainer.End", "BorderColor": "uiGold",
        "BorderThickness": "1", "Color": "uiGold", "FillPortions": "0", "FontWeight": "FontWeight.Bold", "Height": "40",
        "OnSelect": "Set(psShowCurrent, false)", "Size": "11", "Text": '"CLOSE"', "Width": "150"}),
], "AutoLayout")
overlay = node("conPsCurOverlay", GC, {"DropShadow": "DropShadow.None", "Fill": "RGBA(0, 0, 0, 0.55)",
    "Height": "Parent.Height", "LayoutAlignItems": "LayoutAlignItems.Center", "LayoutDirection": "LayoutDirection.Vertical",
    "LayoutJustifyContent": "LayoutJustifyContent.Center", "Visible": "psShowCurrent && !IsBlank(psCurrent)",
    "Width": "Parent.Width", "X": "0", "Y": "0"}, [panel], "AutoLayout")
write("20f", [overlay], "PlanningScreen")
