
import win32com.client
import os

word = win32com.client.Dispatch('Word.Application')
word.Visible = False

# Open template
template_path = os.path.abspath(r'C:\Users\DELL\Downloads\PBL Report (Machine Learning - CS3505) FINAL (1).docx1.docx')
doc_template = word.Documents.Open(template_path)

# Open our generated doc
target_path = os.path.abspath(r'C:\Users\DELL\OneDrive\Desktop\ML project\Project_Documentation_Report_v3.docx')
doc_target = word.Documents.Open(target_path)

for i in range(1, doc_template.Sections.Count + 1):
    src_section = doc_template.Sections(i)
    for j in range(1, doc_target.Sections.Count + 1):
        tgt_section = doc_target.Sections(j)
        
        src_section.Headers(1).Range.Copy()
        tgt_section.Headers(1).Range.Paste()
        
        src_section.Headers(2).Range.Copy()
        tgt_section.Headers(2).Range.Paste()
        
        src_section.Headers(3).Range.Copy()
        tgt_section.Headers(3).Range.Paste()
        
        # footers
        src_section.Footers(1).Range.Copy()
        tgt_section.Footers(1).Range.Paste()

# save to pdf as well to test
pdf_path = os.path.abspath(r'C:\Users\DELL\OneDrive\Desktop\ML project\Project_Documentation_Report_v3_with_header.pdf')
doc_target.SaveAs(os.path.abspath(r'C:\Users\DELL\OneDrive\Desktop\ML project\Project_Documentation_Report_v3_with_header.docx'))
doc_target.SaveAs(pdf_path, 17) # 17 is pdf format
doc_target.Close()
doc_template.Close()
word.Quit()
print('Done!')

