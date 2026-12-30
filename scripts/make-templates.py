"""Builds the Word practice templates in public/templates/.

Run once with: python3 scripts/make-templates.py
After that, the .docx files are the source. Open them in Word to change the wording.
Tags in {curly braces} are filled in by the page when a clinician downloads a copy.
"""
from datetime import datetime, timezone
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = Path(__file__).resolve().parent.parent / "public" / "templates"
BAND = "Practice copy from the Conversion Trail. Not a form to file. Draft the real document from the clinic's approved template."


def new_doc(title, sub=None, name=None):
    d = Document()
    who = d.core_properties
    who.author = who.last_modified_by = "The Conversion Trail"
    who.title = (name or title) + ", practice copy"
    who.comments = ""
    who.created = who.modified = datetime.now(timezone.utc)
    st = d.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    band = d.add_paragraph()
    r = band.add_run(BAND)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x6A, 0x5D, 0x46)
    h = d.add_heading(title, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if sub:
        p = d.add_paragraph(sub)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return d


def para(d, *parts):
    """parts: plain strings, or (text, 'b') for bold."""
    p = d.add_paragraph()
    for part in parts:
        if isinstance(part, tuple):
            p.add_run(part[0]).bold = True
        else:
            p.add_run(part)
    return p


def numbered(d, items):
    for head, body in items:
        p = d.add_paragraph(style="List Number")
        p.add_run(head + " ").bold = True
        p.add_run(body)


def sign_all(d, cap, date):
    """One signature block for each member. The page fills {signers} with one, two or three names."""
    d.add_paragraph("{#signers}")
    d.add_paragraph("______________________________")
    para(d, ("{name}", "b"))
    d.add_paragraph(cap)
    d.add_paragraph("Date: " + date)
    d.add_paragraph("{/signers}")


def sign(d, rows, date):
    for name, cap in rows:
        d.add_paragraph()
        d.add_paragraph("______________________________")
        para(d, (name, "b"))
        d.add_paragraph(cap)
        d.add_paragraph("Date: " + date)


def engage():
    d = new_doc("Engagement letter")
    para(d, "{today}")
    para(d, "Dear {greeting}:")
    para(d, "Thank you for choosing the {clinicName}. This letter confirms the terms on which the clinic will represent ", ("{company}", "b"), ' (the "Company").')
    numbered(d, [
        ("Scope.", "The clinic will assist the Company with its conversion from a {homeState} limited liability company into a {targetState} corporation and with the organizational documents of the corporation."),
        ("Outside the scope.", "Tax advice and valuation advice are not part of this engagement. The Company should consult a tax advisor."),
        ("Who does the work.", "Student clinicians work under the supervision of a licensed attorney."),
        ("The client.", "The clinic represents the Company, not {notPeople} individually."),
        ("Other terms.", "[Remaining clinic terms from the approved template.]"),
    ])
    para(d, "{signLine}")
    para(d, "Sincerely,")
    para(d, "{clinician}, student clinician, {clinicName}")
    sign_all(d, "Member, {company}", "____________")
    d.save(OUT / "engage.docx")


def memc():
    d = new_doc("{consentTitle}", "{company}", name="Members' written consent")
    para(d, "The undersigned, being {undersigned} of {company}, a {homeState} limited liability company, {consents} to the following resolutions.")
    numbered(d, [
        ("Plan.", "The Plan of Conversion of {company} into {newCompany}, a {targetState} corporation, is approved."),
        ("Charter and bylaws.", "The Certificate of Incorporation and the bylaws attached to the plan are approved."),
        ("Units.", "The conversion of units into shares of common stock as the plan provides is approved."),
        ("Directors and officers.", "The directors and officers named in the plan are approved."),
        ("Filings.", "{memberA} is authorized to sign and file the Certificate of Conversion, the Certificate of Incorporation and the {homeState} filings."),
    ])
    para(d, "{signNote}")
    sign_all(d, "Member", "{signDate}")
    d.save(OUT / "memc.docx")


def notices():
    d = new_doc("Notice of new name and form", "To customers, vendors, landlord, lender and insurer")
    para(d, "[Date]")
    para(d, "Dear [Name]:")
    para(d, "Effective {effDate}, {company} converted into a {targetState} corporation named ", ("{newCompany}", "b"), ".")
    para(d, "It is the same company with a new name and form. Our agreements with you continue. Please update your records to the new name.")
    para(d, "If you need anything else for your files, write to me at [email].")
    para(d, "Sincerely,")
    sign(d, [("{memberA}", "President, {newCompany}")], "{effDate}")
    d.save(OUT / "notices.docx")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    engage()
    memc()
    notices()
    print("Wrote", ", ".join(p.name for p in sorted(OUT.glob("*.docx"))))
