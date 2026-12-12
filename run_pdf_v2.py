import win32com.client
import os

word = win32com.client.Dispatch('Word.Application')
word.Visible = False
word.DisplayAlerts = 0

try:
    template_path = os.path.abspath(r'C:\Users\DELL\OneDrive\Desktop\ML project\template_local.docx')
    print('Opening template...')
    doc_template = word.Documents.Open(
        FileName=template_path, ConfirmConversions=False, ReadOnly=False,
        AddToRecentFiles=False, NoEncodingDialog=True
    )
    doc_template.Final = False
    print('Template opened. Paragraphs:', doc_template.Paragraphs.Count)

    # Delete ALL paragraphs in the template body (reverse order to keep indices valid)
    total = doc_template.Paragraphs.Count
    print(f'Deleting all {total} paragraphs...')
    for i in range(total, 0, -1):
        try:
            doc_template.Paragraphs(i).Range.Delete()
        except:
            pass
    print('All paragraphs deleted. Remaining:', doc_template.Paragraphs.Count)

    # Open the v3 report which has all the correct content
    gen_path = os.path.abspath(r'C:\Users\DELL\Downloads\Project_Documentation_Report_v3.docx')
    print('Opening source doc:', gen_path)
    doc_gen = word.Documents.Open(
        FileName=gen_path, ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False
    )
    print('Source doc opened. Paragraphs:', doc_gen.Paragraphs.Count)

    # Select all content and copy
    doc_gen.Content.Copy()

    # Paste into template
    paste_rng = doc_template.Content
    paste_rng.Collapse(0)  # collapse to end
    paste_rng.Paste()
    print('All content pasted. Template paragraphs now:', doc_template.Paragraphs.Count)

    doc_gen.Close(False)

    # Save as PDF
    pdf_out = os.path.abspath(r'C:\Users\DELL\Downloads\Medical_AI_Platform_Report.pdf')
    doc_template.SaveAs(pdf_out, 17)
    print('Saved PDF:', pdf_out)

    # Also save as DOCX for reference
    docx_out = os.path.abspath(r'C:\Users\DELL\Downloads\Medical_AI_Platform_Report.docx')
    doc_template.SaveAs(docx_out)
    doc_template.Close(False)
    print('SUCCESS')

except Exception as e:
    import traceback
    print('ERROR:', e)
    traceback.print_exc()
finally:
    try:
        word.Quit()
    except:
        pass
