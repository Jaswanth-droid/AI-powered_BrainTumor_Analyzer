import win32com.client
import os

print('Starting Word...')
word = win32com.client.Dispatch('Word.Application')
word.Visible = False
word.DisplayAlerts = 0

try:
    template_path = os.path.abspath(r'C:\Users\DELL\Downloads\PBL Report (Machine Learning - CS3505) FINAL (1).docx1.docx')
    print('Opening template:', template_path)
    # Open with arguments to suppress warnings
    doc_template = word.Documents.Open(
        FileName=template_path,
        ConfirmConversions=False,
        ReadOnly=False,
        AddToRecentFiles=False,
        NoEncodingDialog=True
    )
    print('Template opened.')

    def replace_text(find_text, replace_text):
        for story in doc_template.StoryRanges:
            story.Find.ClearFormatting()
            story.Find.Replacement.ClearFormatting()
            story.Find.Execute(find_text, False, False, False, False, False, True, 1, False, replace_text, 2)

    print('Replacing text...')
    replace_text('ONLINE PAYMENT FRAUD DETECTION', 'MEDICAL AI PLATFORM')
    replace_text('USING MACHINE LEARNING', 'BRAIN TUMOR DETECTION AND STROKE RISK PREDICTION')
    replace_text('DHILIP KUMAR R — 2104251040201', 'G. JASWANTH')
    replace_text('PRITHVIRAJ S — 2104251040713', 'SHYAM PRASATH R')
    replace_text('DHILIP KUMAR R (Register No. 2104251040201)', 'G. JASWANTH')
    replace_text('PRITHVIRAJ S (Register No. 2104251040713)', 'SHYAM PRASATH R')
    replace_text('DHILIP KUMAR R (2104251040201)', 'G. JASWANTH')
    replace_text('PRITHVIRAJ S (2104251040713)', 'SHYAM PRASATH R')

    replace_text('Digital and mobile-money platforms have made person-to-person and business payment', 'The Medical AI Platform is a dual-function system integrating classical ML and computer vision for healthcare diagnostics. It predicts stroke risk using a Random Forest model on tabular clinical data (94.5% accuracy) and detects brain tumors from MRI scans using a MobileNetV3 CNN (98.2% accuracy).')

    print('Deleting old chapters...')
    rng = doc_template.Content
    success = rng.Find.Execute('CHAPTER 1: INTRODUCTION', False, False, False, False, False, True, 1, False, '', 0)
    if success:
        rng.End = doc_template.Content.End
        rng.Delete()

    gen_path = os.path.abspath(r'C:\Users\DELL\OneDrive\Desktop\ML project\Project_Documentation_Report_v3.docx')
    print('Opening generated document:', gen_path)
    doc_gen = word.Documents.Open(
        FileName=gen_path,
        ConfirmConversions=False,
        ReadOnly=True,
        AddToRecentFiles=False,
        NoEncodingDialog=True
    )

    print('Copying new chapters...')
    rng_gen = doc_gen.Content
    success_gen = rng_gen.Find.Execute('CHAPTER 1: INTRODUCTION', False, False, False, False, False, True, 1, False, '', 0)
    if success_gen:
        rng_gen.End = doc_gen.Content.End
        rng_gen.Copy()

        print('Pasting into template...')
        paste_rng = doc_template.Content
        paste_rng.Collapse(0) # collapse to end
        paste_rng.Paste()
    
    print('Closing gen doc...')
    doc_gen.Close(False)

    pdf_out = os.path.abspath(r'C:\Users\DELL\Downloads\Medical_AI_Platform_Final.pdf')
    print('Saving as PDF:', pdf_out)
    doc_template.SaveAs(pdf_out, 17) # 17 is wdFormatPDF
    
    docx_out = os.path.abspath(r'C:\Users\DELL\Downloads\Medical_AI_Platform_Final.docx')
    print('Saving as DOCX:', docx_out)
    doc_template.SaveAs(docx_out)
    
    doc_template.Close(False)
    print('SUCCESS')
except Exception as e:
    print('ERROR:', e)
finally:
    word.Quit()
