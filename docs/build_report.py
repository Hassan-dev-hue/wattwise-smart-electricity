#!/usr/bin/env python3
"""Build WattWise 5-page A4 report DOCX (light orange/white professional)."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

ORANGE = "D96C00"; DARK = "7A3B00"; LIGHT = "FFF3E6"; GREY = "5B5B5B"; AMBER="F5A623"
doc = Document()
for s in doc.sections:
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin = s.bottom_margin = Cm(1.6)
    s.left_margin = s.right_margin = Cm(1.9)

style = doc.styles['Normal']
style.font.name = 'Calibri'; style.font.size = Pt(10.5)
style.font.color.rgb = RGBColor(0x33,0x33,0x33)
style.paragraph_format.space_after = Pt(5); style.paragraph_format.line_spacing = 1.07

def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd')
    sh.set(qn('w:fill'), color); sh.set(qn('w:val'), 'clear'); tcPr.append(sh)

def para(text="", size=10.5, bold=False, color=None, align=None, after=5, italic=False):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(after)
    if align: p.alignment = align
    r = p.add_run(text); r.font.size = Pt(size); r.bold = bold; r.italic = italic
    if color: r.font.color.rgb = RGBColor.from_string(color)
    return p

def heading(num, text):
    p = para(f"{num}  {text}", 13, True, ORANGE, after=4)
    pPr = p._p.get_or_add_pPr(); pb = OxmlElement('w:pBdr'); bot = OxmlElement('w:bottom')
    bot.set(qn('w:val'),'single'); bot.set(qn('w:sz'),'12'); bot.set(qn('w:color'),AMBER); bot.set(qn('w:space'),'2')
    pb.append(bot); pPr.append(pb); return p

def bullets(items):
    for it in items:
        p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.space_after = Pt(2)
        r = p.add_run(it); r.font.size = Pt(10.5)

def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i,h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = h; shade(c, ORANGE)
        for par in c.paragraphs:
            for r in par.runs: r.bold=True; r.font.size=Pt(9.5); r.font.color.rgb=RGBColor(0xFF,0xFF,0xFF)
    for ri,row in enumerate(rows):
        cells = t.add_row().cells
        for i,val in enumerate(row):
            cells[i].text = str(val)
            if ri % 2 == 1: shade(cells[i], LIGHT)
            for par in cells[i].paragraphs:
                par.paragraph_format.space_after = Pt(1)
                for r in par.runs: r.font.size = Pt(9.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def footer_pagenum():
    sec = doc.sections[0]; fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("WattWise — Hassan Raza (BSAIMA-25-24) · CS-511 Data Structures · Page ")
    r.font.size = Pt(8); r.font.color.rgb = RGBColor.from_string(GREY)
    fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), 'PAGE'); fp._p.append(fld)
    r2 = fp.add_run(" of 5"); r2.font.size = Pt(8); r2.font.color.rgb = RGBColor.from_string(GREY)
footer_pagenum()

# ---------- PAGE 1: COVER ----------
logo = os.path.expanduser("~/workspace/wattwise-smart-electricity/frontend/assets/university-of-layyah-logo.png")
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(logo, width=Cm(3.2))
para("UNIVERSITY OF LAYYAH", 13, True, DARK, WD_ALIGN_PARAGRAPH.CENTER, 1)
para("Department of Computer Science", 11, False, GREY, WD_ALIGN_PARAGRAPH.CENTER, 10)
para("WattWise", 34, True, ORANGE, WD_ALIGN_PARAGRAPH.CENTER, 2)
para("Smart Electricity Load Balancing &\nPower Optimization System", 15, True, DARK, WD_ALIGN_PARAGRAPH.CENTER, 8)
para("A Data Structures Project — CS-511", 11, False, GREY, WD_ALIGN_PARAGRAPH.CENTER, 12, italic=True)
table(["Student", "Hassan Raza"],
      [["Roll Number","BSAIMA-25-24"],["Program","BS Artificial Intelligence"],
       ["Section / Semester","Section A · 3rd Semester"],["Course","CS-511 Data Structures"],
       ["Instructor","Muhammad Arshad"],["Date","28 December 2026"]])
para("Abstract", 12, True, ORANGE, after=3)
para("WattWise is a full-stack web system that manages household electricity load intelligently. "
     "Every appliance has watts and a priority; when total demand exceeds the available capacity, "
     "a Priority Queue (binary heap) runs the most important appliances first and defers the rest, "
     "so the load never crosses the safe limit. The system also includes appliance management, "
     "search and sorting visualizers, a DSA Lab covering the main Data Structures topics, live "
     "performance benchmarks, a complexity table, and printable reports. It opens directly to the "
     "dashboard with no login, stores data in SQLite, and is verified by automated tests.")
table(["Key Facts","Detail"],
      [["Modules","Dashboard, Appliances, Balancer, Search, Sorting, DSA Lab, Performance, Complexity, Reports"],
       ["DSA Lab Topics","11 main topics"],["Automated Tests","6 passed"],
       ["Example Result","4,900 W running within 5,000 W capacity, 2 appliances deferred"]])
doc.add_page_break()

# ---------- PAGE 2 ----------
heading("1","Problem Statement")
para("Homes and hostels often switch on many appliances at once. When the total load crosses the "
     "available capacity, the breaker trips and everything stops — including important loads such as "
     "a fridge or a fan. The real problem is not only how much power is used, but which appliances "
     "should run first when power is limited.")
heading("2","Objectives")
bullets(["Keep total running load within a safe watt capacity at all times.",
         "Give important appliances priority over less important ones automatically.",
         "Show every Data Structure working live in a DSA Lab, not only in theory.",
         "Make the system simple: no login, direct dashboard, clear screens."])
heading("3","System Modules")
table(["Module","What It Does"],
      [["Dashboard","Capacity, demand, running and deferred load, priority chart and load meter"],
       ["Appliances","Add, edit, delete and switch appliances on/off with watts, priority, room and hours"],
       ["Balancer","Priority Queue scheduling: urgent appliances run first, extra load is deferred with a reason"],
       ["Search","Linear Search O(n) and Binary Search O(log n) with step highlighting"],
       ["Sorting","Bubble, Selection, Merge and Quick Sort as animated bars"],
       ["DSA Lab","11 main Data Structures topics, each interactive with animation and complexity"],
       ["Performance","Live benchmarks measured on the device"],
       ["Complexity","Time and space complexity table with WattWise use of each structure"],
       ["Reports","CSV export and print-ready summary"]])
heading("4","Example")
para("With a capacity of 5,000 W and total demand of 7,050 W, WattWise runs appliances totalling "
     "4,900 W in priority order and defers 2 low-priority appliances. The breaker stays safe and "
     "the important load keeps running.")
doc.add_page_break()

# ---------- PAGE 3 ----------
heading("5","System Architecture")
table(["Layer","Technology","Role"],
      [["Frontend","HTML, CSS, JavaScript","Screens, cards, charts and DSA Lab animations"],
       ["Backend","Python HTTP server","REST API, balancer logic and Data Structures"],
       ["Database","SQLite","Appliances saved permanently, sample data on first run"],
       ["API","REST endpoints","Frontend and backend communicate through /api routes"]])
para("The frontend never touches the database directly. When a button is pressed, the frontend sends "
     "an API request; the backend applies the Data Structure, updates SQLite, and returns the result "
     "for the screen. No installation is needed beyond Python: one command starts the whole system.")
heading("6","Database and API Summary")
table(["API Endpoint","Purpose"],
      [["GET /api/dashboard","Capacity, demand, running and deferred summary"],
       ["GET /api/balancer","Priority-ordered running and deferred appliances"],
       ["GET/POST /api/appliances","List and add appliances"],
       ["PUT/DELETE /api/appliances/:id","Edit and delete an appliance"],
       ["POST /api/appliances/:id/toggle","Switch an appliance on or off"],
       ["GET /api/search","Linear or binary search by watts"],
       ["GET /api/report.csv","Download the report as CSV"]])
heading("7","How the Balancer Works")
bullets(["All switched-on appliances enter a Priority Queue ordered by priority.",
         "The highest-priority appliance is taken first; if its watts fit in the remaining capacity, it runs.",
         "If it does not fit, it is deferred with a clear reason instead of tripping the breaker.",
         "Changing the capacity re-runs the balancer instantly, so the effect is visible live."])
doc.add_page_break()

# ---------- PAGE 4 ----------
heading("8","Data Structures Used")
table(["Data Structure","Where Used in WattWise","Complexity"],
      [["Priority Queue (Heap)","Balancer: urgent appliances first","Insert/extract O(log n)"],
       ["Queue","DSA Lab: Simple, Circular and Priority tabs","Enqueue/dequeue O(1)"],
       ["Stack","Undo action and expression evaluation","Push/pop O(1)"],
       ["Hash Table","Fast appliance lookup by key","Average O(1)"],
       ["Binary Search Tree","Ordered watts, insert/search/delete with predecessor","Average O(log n)"],
       ["Tree & Traversal","Preorder, Inorder, Postorder animation","O(n)"],
       ["Graph BFS/DFS","Room and appliance network traversal","O(V+E)"],
       ["MST (Kruskal/Prim)","Cheapest wiring network between rooms","O(E log E)"],
       ["Dijkstra","Shortest path in the network graph","O(E log V)"],
       ["Hashing","Linear probing and chaining visualizer","Average O(1)"],
       ["Sorting","Bubble, Selection, Merge, Quick animated bars","O(n²) to O(n log n)"],
       ["Searching","Linear and Binary search by watts","O(n) and O(log n)"]])
heading("9","DSA Lab Topics")
para("Stack · Queue (one module with Simple, Circular and Priority tabs) · Stack & Queue "
     "Implementation · Tree & Types of Tree · Binary Tree Traversal · Graph BFS/DFS · "
     "Minimum Spanning Tree · Hashing · Infix, Prefix and Postfix · BST · Dijkstra.")
para("Each topic has a simple input, a few buttons, a live animated diagram — including a real "
     "node-and-edge tree and graph — a status line explaining the step, and a one-line complexity. "
     "In the BST, values can be added and removed live; deleting a node with two children uses the "
     "inorder predecessor method.")
doc.add_page_break()

# ---------- PAGE 5 ----------
heading("10","Testing and Results")
table(["Test Area","Result"],
      [["Automated unit tests","6 passed"],
       ["Balancer at 5,000 W","4,900 W running, 2 deferred, capacity never crossed"],
       ["Binary search","750 W appliance found correctly"],
       ["Appliance CRUD","Add, edit, delete and on/off verified with SQLite persistence"],
       ["DSA Lab","All 11 topics open and operate; BST add/remove verified"],
       ["Reports","CSV export and print view working"]])
heading("11","Limitations and Future Work")
bullets(["Appliance data is entered manually; real smart-meter integration is future work.",
         "The system simulates control; it does not switch real appliances.",
         "Future: solar input, bill estimation, and mobile app notifications."])
heading("12","Conclusion")
para("WattWise shows that Data Structures solve a real daily problem. A Priority Queue keeps "
     "electricity load safe and fair, search and sorting make appliance data easy to handle, and "
     "the DSA Lab makes every main topic visible and interactive. The project is full-stack, simple "
     "to run, and ready to demonstrate live.")
para("GitHub: https://github.com/Hassan-dev-hue", 10, True, DARK, after=2)
para("LinkedIn: https://www.linkedin.com/in/hassan-raza-393ba2384", 10, True, DARK, after=8)
para("Thank you.", 12, True, ORANGE, WD_ALIGN_PARAGRAPH.CENTER)

out = os.path.expanduser("~/workspace/your_files/WattWise-Project-Report.docx")
doc.save(out); print("saved", out)
