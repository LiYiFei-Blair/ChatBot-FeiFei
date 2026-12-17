"""Builds three made-up briefs for testing. They are NOT real UAL documents."""
from pathlib import Path

OUT = Path(__file__).parent / "samples"
OUT.mkdir(exist_ok=True)

def pdf_a():
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(str(OUT / "brief_A_chatbot.pdf"), pagesize=A4)
    y = 800
    for line in ["Conversational Interfaces: Final Chatbot Project", "",
                 "Brief released: 3 November 2025.",
                 "Tutorials run on Thursdays, starting 6 Nov, and are optional."]:
        c.drawString(60, y, line); y -= 20
    c.showPage()
    y = 800
    for line in ["Assessment details", "",
                 "Work-in-progress presentation is due 4 December.",
                 "Submission deadline: Thursday 18 December 2025, 14:00 GMT",
                 "Feedback will be returned by 22 January 2026."]:
        c.drawString(60, y, line); y -= 20
    c.save()

def docx_b():
    import docx
    d = docx.Document()
    d.add_paragraph("Studio Practice 2: Unit Handbook")
    d.add_paragraph("Release date: 1 Oct. Term begins 12 January.")
    t = d.add_table(rows=2, cols=2)
    t.rows[0].cells[0].text = "Interim hand-in"
    t.rows[0].cells[1].text = "12/01/2026 at 12 noon"
    t.rows[1].cells[0].text = "Final submission"
    t.rows[1].cells[1].text = "Friday 6 March, 4pm"
    d.add_paragraph("The end-of-year exhibition opens on 14 March 2026.")
    d.save(str(OUT / "handbook_B_studio.docx"))

def txt_c():
    (OUT / "brief_C_portfolio.txt").write_text(
        "Digital Portfolio Unit\n\nOpen studio on 20 Nov for questions.\n\nDeadline:\n15 Jan 2026\n\n"
        "You must upload your portfolio no later than 23:59 on 2 February 2026.\n", encoding="utf-8")

if __name__ == "__main__":
    pdf_a(); docx_b(); txt_c()
    print("samples written to", OUT)
