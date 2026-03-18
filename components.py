from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Preformatted, Table, TableStyle
from theme import THEME

def hstyle(color=None):
    return ParagraphStyle(name="H", fontName="Helvetica-Bold", fontSize=16, leading=20,
                          textColor=color or THEME["primary"], spaceAfter=8)

def bstyle():
    return ParagraphStyle(name="B", fontName="Helvetica", fontSize=10, leading=14,
                          textColor=THEME["dark"], spaceAfter=6)

def cover_title():
    return ParagraphStyle(name="CT", fontName="Helvetica-Bold", fontSize=28, leading=34,
                          textColor=THEME["dark"], alignment=1)

def cover_sub():
    return ParagraphStyle(name="CS", fontName="Helvetica", fontSize=13, leading=18,
                          textColor=THEME["muted"], alignment=1)

def small_meta():
    return ParagraphStyle(name="SM", fontName="Helvetica", fontSize=9, leading=12,
                          textColor=THEME["muted"], alignment=1)

def render_table(data):
    t = Table(data, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),THEME["primary"]),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("GRID",(0,0),(-1,-1),0.5,THEME["border"]),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,THEME["light"]]),
        ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
    ]))
    return t

def render_code(code):
    return Preformatted(code, ParagraphStyle(name="Code", fontName="Courier", fontSize=8.5,
                                             leading=10.5, textColor=THEME["dark"],
                                             backColor=THEME["code_bg"], borderWidth=0.7,
                                             borderColor=THEME["border"], borderPadding=8))

def render_callout(text, style_name="box"):
    body = Paragraph(text, bstyle())
    tbl = Table([[body]], colWidths=["100%"])
    if style_name=="border":
        st=[("BACKGROUND",(0,0),(-1,-1),colors.white),("LINEBEFORE",(0,0),(-1,-1),3,THEME["accent"])]
    elif style_name=="highlight":
        st=[("BACKGROUND",(0,0),(-1,-1),THEME["callout_bg"]),("BOX",(0,0),(-1,-1),0.7,THEME["primary"])]
    else:
        st=[("BACKGROUND",(0,0),(-1,-1),THEME["light"]),("BOX",(0,0),(-1,-1),0.7,THEME["border"])]
    tbl.setStyle(TableStyle(st + [
        ("LEFTPADDING",(0,0),(-1,-1),10),("RIGHTPADDING",(0,0),(-1,-1),10),
        ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
    ]))
    return tbl
