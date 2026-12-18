from pathlib import Path
import fitz
from docx import Document
from openpyxl import Workbook
from PIL import Image, ImageDraw
ROOT=Path(__file__).parent/"data"; ROOT.mkdir(exist_ok=True)
def pdf(path,text):
 d=fitz.open(); p=d.new_page(); p.insert_textbox((50,50,550,780),text,fontsize=12); d.save(path)
pdf(ROOT/"policy.pdf","HR POLICY\nEmployees must maintain professional conduct and follow company policies. Leave requests require manager approval.")
pdf(ROOT/"safety.pdf","WORKPLACE SAFETY\nKeep emergency exits clear. Report hazards to the facilities team immediately.")
# scanned page: render text into image and embed image-only PDF
img=Image.new("RGB",(1200,1600),"white"); ImageDraw.Draw(img).text((80,100),"SCANNED POLICY\nEmployees must protect confidential company information.",fill="black")
img.save(ROOT/"scan.png")
d=fitz.open(); p=d.new_page(width=600,height=800); p.insert_image(p.rect,filename=str(ROOT/"scan.png")); d.save(ROOT/"scanned_policy.pdf"); (ROOT/"scan.png").unlink()
doc=Document(); doc.add_heading("Employee Handbook",0); doc.add_paragraph("Employees should arrive on time, respect colleagues and protect confidential information."); doc.save(ROOT/"handbook.docx")
wb=Workbook(); a=wb.active; a.title="Employees"; a.append(["emp_id","name","department"]); a.append([101,"Anu","IT"]); a.append([102,"Ravi","HR"])
b=wb.create_sheet("Leaves"); b.append(["emp_id","leave_type","balance"]); b.append([101,"Annual",12]); b.append([102,"Sick",8]); wb.save(ROOT/"leave_data.xlsx")
print("Created 5 source files (including scanned PDF).")
