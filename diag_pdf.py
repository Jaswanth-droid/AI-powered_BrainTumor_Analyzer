import win32com.client
import os

word = win32com.client.Dispatch('Word.Application')
word.Visible = False
word.DisplayAlerts = 0

try:
    template_path = os.path.abspath(r'C:\Users\DELL\OneDrive\Desktop\ML project\template_local.docx')
    print('Opening template...')
    doc_template = word.Documents.Open(
        FileName=template_path,
        ConfirmConversions=False,
        ReadOnly=False,
        AddToRecentFiles=False,
        NoEncodingDialog=True
    )
    
    doc_template.Final = False
    
    # Check for content controls
    print('Content controls count:', doc_template.ContentControls.Count)
    
    # Check for section protection
    for i in range(1, doc_template.Sections.Count + 1):
        sec = doc_template.Sections(i)
        print(f'Section {i} protection:', sec.ProtectedForForms)

    # Try to select a paragraph and type something
    try:
        p = doc_template.Paragraphs(1)
        p.Range.InsertBefore('TEST ')
        print('Edit succeeded!')
        p.Range.Delete()
    except Exception as e2:
        print('Edit failed with:', e2)

    doc_template.Close(False)

except Exception as e:
    import traceback
    print('ERROR:', e)
    traceback.print_exc()
finally:
    try:
        word.Quit()
    except:
        pass
