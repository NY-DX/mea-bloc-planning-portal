# MEA Bloc Personnel Planning Portal: working notes

Canvas app (Power Apps) on SharePoint lists: EmployeeTable, EmployeeStatusTable,
DepartmentTable, DepartmentStatusTable. `docs/SPEC.md` describes the old screens'
business rules and known problems. `Src/` is the readable source exported from the
.msapp (for review and diffs only; Studio does not load it, see below).

## How changes reach the app
- Studio "Paste code" (right-click a screen or container) accepts control YAML.
  **It processes only about 100 lines per paste**; anything after that is silently
  dropped, including the rest of a long formula. Keep each paste at or under 85 lines.
  `tools/pa_render.py` renders a control tree and `split_bfs` splits it into pastes,
  each naming the container to paste into (see `tools/piece4_form.py`).
- Long formulas go in by hand: select the control, choose the property, paste into
  the formula bar (no line limit there).
- Pasted controls are appended at the end of the target container.
- Importing a repacked .msapp works, but Studio loads `Controls/*.json`, not
  `Src/*.pa.yaml`; edits to Src alone are ignored.

## Rules learned the hard way
- Use only control types and properties the app already uses (check `Src/`).
  Known good: GroupContainer@1.5.0 (Variant AutoLayout), Label@2.5.1 (classic, has
  Color/Fill/Border*), ComboBox@0.0.51, Toggle@1.1.5, TextInput@0.0.54,
  Gallery@2.15.0 (Variant BrowseLayout_Vertical_ThreeTextVariant_ver5.0).
- `Tooltip` is not valid on Button@0.0.45. Pasting a classic button gets it upgraded
  to ModernButton and drops properties; buttons are styled Labels with OnSelect.
- In auto-layout containers, set `FillPortions: =0` on anything with a fixed
  Height/Width, otherwise it stretches.
- In Patch, write record literals inline. Building the change record in a variable or
  `With` and passing it to Patch was rejected ("invalid arguments").
- For Choice/Lookup columns, write the combo box's `.Selected` record (it comes from
  `Choices(...)`, so the type matches).

## New screen (PlanningScreen)
Built piece by piece from `rebuild/` (numbered files). Everything it creates is
prefixed `ps` (variables, collections) and it does not depend on the old screens.
Theme and shared tables are named formulas in App.Formulas (`ui*`, `gradeLadder`).
Repo: commit every piece; the old screens stay until PlanningScreen replaces them.

## SharePoint delegation (critical: records silently disappear past 500/2000 rows)
- `EmployeeStatusTable.Employee` is a lookup that displays the employee's **ID** (changed from
  LastName). Filter with `Employee.Value = Text(<employee ID>)`; `Employee.Id = ...` is NOT
  delegated (Power Apps would only see the first 500/2000 rows and Save could create duplicates).
- Lookup `.Value` and plain-column `=` filters are delegated; functions like `Lower()` on a
  column are not. Check the App checker for "OpNotSupportedByColumn" after every change.
- Delete via records already loaded with a delegated filter (`Remove(List, Filter(psStatus, ...))`).

## Planning sessions
- `EmployeeStatusTable.PlanningSession` (Number) = the fiscal year in which a record was planned
  (`psSession` = current fiscal base year; switches on 1 April). The screen reads, saves, copies
  and deletes only current-session rows (`psStatus`); `psHistory` holds all of an employee's rows.
- Pre-fill has ONE source per year and never uses another session: the first planning year
  pre-fills from the current position (`EmployeeCurrentTable`, `psPreCur`) except Promotion,
  Resignation and Succession, which are never pre-filled (only this year's record); later
  years pre-fill from the year before in this session only (`psPrev`). The previous session's
  plan for the same year (`psHint`) is shown only in caption brackets, never pre-filled.
- **Never change earlier sessions' data** (business rule: last year's plans must stay as they were).
  Everything that edits or deletes must work on `psStatus` (current session) only, never on
  `psHistory` or `psAllStatus` (which hold other sessions too).
- The overview is read-only (no OnSelect anywhere in it).
- Planned hires belong to the session they were planned in: `EmployeeTable.PlannedSession`
  (stamped on CREATE). The list shows only this session's hires; each overview session view
  shows only that session's hires.
- Gotcha: a column read only inside `ForAll(Filter(EmployeeTable, ...) As emp, {...})` can come
  back blank (seen with `PlannedSession`). Read such values with `LookUp(List, ID = emp.ID).Column`.

## Roles (version 22)
- GM: `DepartmentTable.GeneralManager` -> sees and EDITS those departments (`psGmDepts`).
- ROO: `DepartmentTable.ROO` (renamed from the first Office Head column) -> view only (`psRooDepts`).
- Office Head: `DepartmentTable.'Office Head'` (a second, separate column) -> view only (`psOhDepts`).
- Full access: the user's `EmployeeTable` row (matched by `Email`) has `FullAccess` = Yes
  -> sees all departments, view only (variable still named `psIsHR`). Roles combine (`psDepts` = union).
- Each `psEmployees` row has `CanEdit`; `psLocked = !psSelected.CanEdit` drives every input,
  Save and Save All. Only GMs add/remove planned hires, only in their own departments.
- Basic users (no role) see "NO ACCESS". This is visibility in the app, not SharePoint security.

## Current position (version 20)
- `EmployeeCurrentTable`: one row per employee, same columns as EmployeeStatusTable minus
  PlanningSession; its Title column is renamed "Employee ID" and formulas use `Title`
  (matched to `EmployeeTable.'Employee ID'`, delegated). HR maintain it from Excel. Loaded into `psCurrent` when an employee is selected.
- CURRENT POSITION button opens a read-only pop-up (`conPsCurOverlay`) with every field.
- The Promotion toggle's OnCheck/OnUncheck must compare against the same default as `Checked`
  (`Coalesce(psRecord.Promotion, false)`), so loading a record never steps the grade.
