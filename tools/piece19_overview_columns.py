"""Overview rows: Address Code column + one-line cells with grade, flags, HR code and mobility region."""
import sys
sys.path.insert(0, sys.argv[1])
from pa_render import node, render
out = sys.argv[2]
LBL = "Label@2.5.1"
VAR = "BrowseLayout_Vertical_ThreeTextVariant_ver5.0"
ADDR_W, NAME_W = 90, 230
REC = "LookUp(psAllStatus, Employee.Id = ThisItem.EmpId && Year(Date) = ThisItem.FY && PlanningSession = psOvSession)"
cell = node("lblPsOvCell", LBL, {
    "Align": "Align.Center", "Color": "uiInk", "FontWeight": "FontWeight.Semibold", "Height": "Parent.TemplateHeight",
    "Size": "9", "Tooltip": "Self.Text", "Width": "Parent.TemplateWidth", "Wrap": "false", "X": "0", "Y": "0",
    "Fill": "With(\n    {r: " + REC + "},\n    If(\n        IsBlank(r), RGBA(0, 0, 0, 0.04),\n"
            "        psOvSession <> psSession, RGBA(212, 160, 23, 0.12),\n"
            "        DateDiff(r.'Last Updated', Today(), TimeUnit.Months) > psOutdatedMonths, RGBA(220, 70, 60, 0.16),\n"
            "        RGBA(90, 190, 110, 0.16)\n    )\n)",
    "Text": "With(\n    {r: " + REC + "},\n    If(\n        IsBlank(r), \"—\",\n"
            "        Substitute(r.RegionalGrade.Value, \"(MEA) \", \"\") &\n"
            "        If(r.Promotion, \" P\", \"\") & If(r.Resignation, \" R\", \"\") & If(r.Succession, \" S\", \"\") &\n"
            "        \" · \" & r.Division.Value &\n"
            "        If(r.Mobility, \" · M - \" & r.MobilityRegion.Value, \"\")\n    )\n)"})
cells = node("galPsOvCells", "Gallery@2.15.0", {
    "BorderThickness": "0", "Height": "Parent.TemplateHeight", "Items": "ForAll(psYears As y, {FY: y.FY, EmpId: ThisItem.ID})",
    "TemplatePadding": "3", "TemplateSize": "Parent.TemplateHeight - 6",
    "Width": f"Parent.TemplateWidth - {ADDR_W + NAME_W}", "WrapCount": "5", "X": str(ADDR_W + NAME_W), "Y": "0"}, [cell], VAR)
addr = node("lblPsOvAddr", LBL, {"Color": "uiMuted", "FontWeight": "FontWeight.Semibold", "Height": "Parent.TemplateHeight",
    "Size": "10", "Text": "ThisItem.AddressCode", "Width": str(ADDR_W - 6), "X": "0", "Y": "0"})
name = node("lblPsOvName", LBL, {"Color": "uiInk", "FontWeight": "FontWeight.Semibold", "Height": "Parent.TemplateHeight",
    "Size": "11", "Text": 'ThisItem.FullName & Switch(ThisItem.Kind, "Planned", "  (planned)", "Mobility", "  (mobility)", "")',
    "Width": str(NAME_W - 10), "X": str(ADDR_W), "Y": "0"})
gal = node("galPsOverview", "Gallery@2.15.0", {"AlignInContainer": "AlignInContainer.Stretch", "BorderThickness": "0",
    "FillPortions": "1", "Items": 'Sort(Filter(psEmployees, Kind <> "Planned" || PlanSession = psOvSession), AddressCode & "|" & Kind & "|" & FullName)',
    "TemplateFill": "RGBA(0, 0, 0, 0)", "TemplateSize": "44"}, [addr, name, cells], VAR)
lines = render(gal)
open(f"{out}/19b-into-conPsOverview.paste.yaml", "w").write("\n".join(lines) + "\n")
head = render(node("lblPsOvHAddr", LBL, {"Color": "uiGold", "FillPortions": "0", "FontWeight": "FontWeight.Bold",
    "Height": "28", "Size": "10", "Text": '"ADDRESS"', "Width": str(ADDR_W - 6)}))
open(f"{out}/19c-into-conPsOvHead.paste.yaml", "w").write("\n".join(head) + "\n")
print("gallery paste:", len(lines), "lines | header paste:", len(head), "lines")
