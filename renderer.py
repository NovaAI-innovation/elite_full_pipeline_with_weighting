import os
from pathlib import Path
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from components import hstyle, bstyle, cover_title, cover_sub, small_meta, render_callout, render_code, render_table
from diagrams import generate_chart
from theme import THEME
from utils import stable_hash

ASSETS = Path(__file__).resolve().parent / "assets"
LOGO = ASSETS / "logo.png"

LAYOUTS = {
 "A":{"role":"dense","image_position":"top","heading_color":THEME["primary"],"callout_style":"box"},
 "B":{"role":"visual","image_position":"right","heading_color":THEME["accent"],"callout_style":"border"},
 "C":{"role":"highlight","image_position":"none","heading_color":THEME["secondary"],"callout_style":"highlight"},
}
RHYTHM = [["A","B","A","C"],["B","A","B","C"],["A","A","B","C"]]

def page_size(name): return letter if name=="LETTER" else A4
def select_rhythm(seed): return RHYTHM[stable_hash(seed)%len(RHYTHM)]

def forced(sec, fb):
    t = sec.get("type","text")
    if t=="code" or "code" in sec: return "A"
    if t in {"chart","text_chart"} or "chart" in sec: return "B"
    if t=="callout" or ("callout" in sec and not sec.get("text")): return "C"
    return fb

class PremiumCanvas(canvas.Canvas):
    def __init__(self, *a, **kw):
        self.document_title = kw.pop("document_title","")
        self.creator_name = kw.pop("creator_name","Agent Gen")
        super().__init__(*a, **kw)

    def draw_branding(self):
        w,h = self._pagesize
        # top bars
        self.setFillColor(THEME["primary"]); self.rect(0,h-15,w,15,fill=1,stroke=0)
        self.setFillColor(THEME["secondary"]); self.rect(0,h-10,w,10,fill=1,stroke=0)
        # white header band
        self.setFillColorRGB(1,1,1); self.rect(18,h-42,w-36,18,fill=1,stroke=0)
        self.setFont("Helvetica",8); self.setFillColor(THEME["muted"])
        self.drawString(24,h-36,self.document_title[:78])
        # footer bar
        self.setFillColor(THEME["accent"]); self.rect(0,0,w,8,fill=1,stroke=0)
        # separator
        self.setStrokeColor(THEME["muted"]); self.setLineWidth(0.3); self.line(20,30,w-20,30)
        # creator + page
        self.setFont("Helvetica",8); self.setFillColor(THEME["muted"])
        self.drawString(20,15,self.creator_name)
        self.setFont("Helvetica",9)
        self.drawRightString(w-20,15,f"Page {self.getPageNumber()}")
        # small logo bottom-right
        if LOGO.exists():
            lw, lh = 14*mm, 14*mm
            self.drawImage(str(LOGO), w-20-lw, 14, width=lw, height=lh, mask="auto")

    def showPage(self):
        if self.getPageNumber()>1: self.draw_branding()
        super().showPage()

    def save(self):
        if self.getPageNumber()>1: self.draw_branding()
        super().save()

def _visual(sec, layout):
    txt = sec.get("text","")
    chart = sec.get("chart")
    imgp = sec.get("image_path")
    img = None
    if chart: img = generate_chart(chart)
    elif imgp and os.path.exists(imgp): img = imgp
    blocks=[]
    if img and layout["image_position"]=="top":
        blocks.append(Image(img, width=420, height=220))
        if txt: blocks += [Spacer(1,8), Paragraph(txt, bstyle())]
        return blocks
    if img and layout["image_position"]=="right":
        left = Paragraph(txt or "", bstyle())
        right = Image(img, width=180, height=120)
        t = Table([[left,right]], colWidths=[330,180])
        t.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),
                               ("LEFTPADDING",(0,0),(-1,-1),0),
                               ("RIGHTPADDING",(0,0),(-1,-1),0),
                               ("TOPPADDING",(0,0),(-1,-1),0),
                               ("BOTTOMPADDING",(0,0),(-1,-1),0)]))
        return [t]
    if txt: return [Paragraph(txt, bstyle())]
    return []

def build_pdf(data, out_path):
    ps = page_size(data.get("page",{}).get("size","A4"))
    doc = SimpleDocTemplate(out_path, pagesize=ps, rightMargin=28, leftMargin=28, topMargin=68, bottomMargin=48,
                            title=data["title"], author=data.get("creator_name","Agent Gen"))
    story=[]
    # cover
    story += [Spacer(1,90)]
    if LOGO.exists(): story += [Image(str(LOGO), width=80*mm, height=80*mm), Spacer(1,18)]
    story += [Paragraph(data["title"], cover_title())]
    if data.get("subtitle"): story += [Spacer(1,10), Paragraph(data["subtitle"], cover_sub())]
    story += [Spacer(1,24), Paragraph(data.get("creator_name","Agent Gen"), small_meta()), PageBreak()]
    # TOC
    story += [Paragraph("Table of Contents", hstyle()), Spacer(1,8)]
    for i, s in enumerate(data["sections"],1):
        story.append(Paragraph(f"{i}. {s['heading']}", bstyle()))
    story.append(PageBreak())
    # sections
    rhythm = select_rhythm(data.get("document_seed") or data["title"])
    for i, sec in enumerate(data["sections"]):
        fb = rhythm[i % len(rhythm)]
        vk = sec.get("layout_variant") or forced(sec, fb)
        layout = LAYOUTS[vk]
        story += [Paragraph(sec["heading"], hstyle(layout["heading_color"])), Spacer(1,6)]
        if sec.get("type","text") in {"text","image","chart","text_image","text_chart"} or \
           any(k in sec for k in ["text","chart","image_path"]):
            story += _visual(sec, layout)
        if "callout" in sec:
            story += [Spacer(1,8), render_callout(sec["callout"], sec.get("callout_style","auto") if sec.get("callout_style")!="auto" else layout["callout_style"])]
        if "table" in sec:
            story += [Spacer(1,8), render_table(sec["table"])]
        if "code" in sec:
            story += [Spacer(1,8), render_code(sec["code"])]
        story.append(Spacer(1,18))
    def cm(*a, **kw):
        return PremiumCanvas(*a, document_title=data["title"], creator_name=data.get("creator_name","Agent Gen"), **kw)
    doc.build(story, canvasmaker=cm)
