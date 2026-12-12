import win32com.client
import os

word = win32com.client.Dispatch('Word.Application')
word.Visible = False
word.DisplayAlerts = 0

try:
    template_path = os.path.abspath(r'C:\Users\DELL\OneDrive\Desktop\ML project\template_local.docx')
    doc_template = word.Documents.Open(
        FileName=template_path, ConfirmConversions=False, ReadOnly=False,
        AddToRecentFiles=False, NoEncodingDialog=True
    )
    doc_template.Final = False

    def replace_text(find_text, replace_text):
        for story in doc_template.StoryRanges:
            story.Find.ClearFormatting()
            story.Find.Replacement.ClearFormatting()
            story.Find.Execute(find_text, False, False, False, False, False, True, 1, False, replace_text, 2)

    replace_text('ONLINE PAYMENT FRAUD DETECTION', 'MEDICAL AI PLATFORM')
    replace_text('USING MACHINE LEARNING', 'BRAIN TUMOR DETECTION AND STROKE RISK PREDICTION')
    replace_text('DHILIP KUMAR R', 'G. JASWANTH')
    replace_text('PRITHVIRAJ S', 'SHYAM PRASATH R')
    replace_text('2104251040201', '2104251040240')
    replace_text('2104251040713', '')
    print('Text replacements done.')

    # Find the paragraph index of CHAPTER 1
    ch1_para_idx = None
    for i in range(1, doc_template.Paragraphs.Count + 1):
        p = doc_template.Paragraphs(i)
        if 'CHAPTER 1' in p.Range.Text:
            ch1_para_idx = i
            print(f'Found CHAPTER 1 at paragraph {i}')
            break

    if ch1_para_idx:
        # Delete from end back to ch1_para_idx (reverse order to keep indices valid)
        total = doc_template.Paragraphs.Count
        print(f'Deleting paragraphs {ch1_para_idx} to {total}...')
        for i in range(total, ch1_para_idx - 1, -1):
            try:
                doc_template.Paragraphs(i).Range.Delete()
            except:
                pass
        print('Paragraphs deleted.')

    # Now open gen doc and insert content
    gen_path = os.path.abspath(r'C:\Users\DELL\OneDrive\Desktop\ML project\Project_Documentation_Report_v3.docx')
    doc_gen = word.Documents.Open(FileName=gen_path, ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False)

    rng_gen = doc_gen.Content
    success_gen = rng_gen.Find.Execute('CHAPTER 1', False, False, False, False, False, True, 1, False, '', 0)
    if success_gen:
        rng_gen.End = doc_gen.Content.End
        rng_gen.Copy()
        paste_rng = doc_template.Content
        paste_rng.Collapse(0)
        paste_rng.Paste()
        print('Content pasted.')
    
    doc_gen.Close(False)

    pdf_out = os.path.abspath(r'C:\Users\DELL\Downloads\Medical_AI_Platform_Final.pdf')
    doc_template.SaveAs(pdf_out, 17)
    print('Saved PDF:', pdf_out)

    docx_out = os.path.abspath(r'C:\Users\DELL\Downloads\Medical_AI_Platform_Final.docx')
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
