import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Font, PatternFill

df = pd.read_csv("outputs/prices_clean.csv", parse_dates=["month"])
wide = df.pivot(index="month", columns="commodity", values="price")
items = ["Onion", "Potato", "Gram Dal", "Tur/Arhar Dal", "Urad Dal", "Moong Dal", "Masoor Dal"]
wb = Workbook(); s = wb.active; s.title = "Summary"; d = wb.create_sheet("Prices")
d.append(["Month"] + items)
for m, r in wide[items].iterrows(): d.append([m.date()] + [float(v) for v in r])
n = len(wide) + 1
for c in d["A"][1:]: c.number_format = "mmm-yy"
s["A1"] = "Price Watch: Rs per kg (Department of Consumer Affairs data, via public repository)"
s.append([]); s.append(["Commodity", "Latest", "12-month avg before latest", "Gap %", "Status"])
s["G3"] = "Alert threshold"; s["G4"] = 0.15; s["G4"].number_format = "0%"; s["G4"].font = Font(name="Arial", color="0000FF")
for i, name in enumerate(items, start=4):
    col = "BCDEFGH"[i-4]
    s.cell(i, 1, name)
    s.cell(i, 2, f"=Prices!{col}{n}")
    s.cell(i, 3, f"=AVERAGE(Prices!{col}{n-12}:{col}{n-1})").number_format = "0.00"
    s.cell(i, 4, f"=B{i}/C{i}-1").number_format = "0.0%"
    s.cell(i, 5, f'=IF(D{i}>$G$4,"ALERT","Normal")')
ch = LineChart(); ch.title = "Onion and potato price"; ch.width = 24
ch.add_data(Reference(d, min_col=2, max_col=3, min_row=1, max_row=n), titles_from_data=True)
ch.set_categories(Reference(d, min_col=1, min_row=2, max_row=n))
ch.roundedCorners = False; ch.title.overlay = False; ch.legend.overlay = False
ch.x_axis.delete = False; ch.y_axis.delete = False; ch.x_axis.number_format = "mmm-yy"
s.add_chart(ch, "A13")
for ws in (s, d):
    for r in ws.iter_rows():
        for c in r:
            if c.coordinate != "G4" or ws.title != "Summary": c.font = Font(name="Arial")
    for col in "ABCDEFGH": ws.column_dimensions[col].width = 18
s.column_dimensions["C"].width = 30
for c in list(s[3])[:5] + list(d[1]):
    c.font = Font(name="Arial", bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E78")
s["A1"].font = Font(name="Arial", bold=True, size=14); d.freeze_panes = "B2"
wb.save("excel/Price_Watch.xlsx")
