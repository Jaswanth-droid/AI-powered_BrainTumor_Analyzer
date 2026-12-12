import docx
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = docx.Document()

# Styles
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(12)

def add_heading(text, level=1):
    h = doc.add_heading(text, level=level)
    h.style.font.name = 'Times New Roman'

def add_paragraph(text, align='left', bold=False):
    p = doc.add_paragraph()
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == 'justify':
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    run = p.add_run(text)
    if bold:
        run.bold = True
    return p

# Cover Page
add_paragraph('CHENNAI INSTITUTE OF TECHNOLOGY', align='center', bold=True)
add_paragraph('DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING', align='center', bold=True)
add_paragraph('PROJECT-BASED LEARNING (PBL) REPORT', align='center', bold=True)
add_paragraph('Machine Learning (CS3505)', align='center', bold=True)
doc.add_paragraph()
add_paragraph('Medical AI Platform: Brain Tumor Detection and Stroke Risk Prediction', align='center', bold=True)
doc.add_paragraph()
add_paragraph('Submitted in partial fulfilment of the requirements for the', align='center')
add_paragraph('Project-Based Learning component of Machine Learning', align='center')
doc.add_paragraph()
add_paragraph('Submitted by', align='center')
add_paragraph('[Student Name 1 (Register No.)]', align='center')
add_paragraph('[Student Name 2 (Register No.)]', align='center')
doc.add_paragraph()
add_paragraph('Under the guidance of', align='center')
add_paragraph('[Faculty Name]', align='center')
add_paragraph('[Designation, Department of CSE]', align='center')
doc.add_paragraph()
add_paragraph('[Month, Year]', align='center')
doc.add_page_break()

# Bonafide Certificate
add_heading('BONAFIDE CERTIFICATE', level=1)
add_paragraph('This is to certify that the Project-Based Learning report titled “Medical AI Platform: Brain Tumor Detection and Stroke Risk Prediction” is a Bonafide record of work carried out by [Student Name(s), Register No(s).] of the Department of Computer Science and Engineering, Chennai Institute of Technology, as part of the continuous, mentor-guided Project-Based Learning (PBL) component of the Machine Learning course during the academic year 2026-2027. This report reflects the team\'s work across the review cycles listed in Section 1 below, not a single end-of-term submission.', align='justify')
doc.add_paragraph()
add_paragraph('Faculty Mentor                        Head of Department', align='left')
add_paragraph('Date: ', align='left')
add_paragraph('Submitted for the PBL evaluation held on [date].', align='left')
add_paragraph('Faculty Mentor: ________________      PBL In-charge: _______________', align='left')
doc.add_page_break()

# Declaration
add_heading('DECLARATION', level=1)
add_paragraph('We declare that this Project-Based Learning report titled “Medical AI Platform: Brain Tumor Detection and Stroke Risk Prediction” reflects our own work carried out under the mentorship of [Faculty Name] across the PBL review cycle. All sources of information used have been duly acknowledged and cited.', align='justify')
add_paragraph('Team Members:')
add_paragraph('[Name, Register No., Signature]')
add_paragraph('[Name, Register No., Signature]')
doc.add_page_break()

# Abstract
add_heading('ABSTRACT', level=1)
add_paragraph('This project presents a dual-function Medical AI Platform focused on predictive analytics and computer vision for healthcare. The first module predicts the risk of stroke based on patient demographics and health indicators using a Random Forest Classifier on a structured clinical dataset. The second module detects and localizes brain tumors from MRI scans using a MobileNetV3 small Convolutional Neural Network with Grad-CAM integration for interpretability. Our models achieved notable performance, providing real-time, explainable diagnostic insights through a unified Flask web application. This approach demonstrates the viability of integrating classical machine learning with deep learning for comprehensive clinical support.', align='justify')
add_paragraph('Keywords: Machine Learning, CNN, Random Forest, Brain Tumor Detection, Stroke Prediction, Grad-CAM')
doc.add_page_break()

# Table of contents (Placeholder)
add_heading('TABLE OF CONTENTS', level=1)
add_paragraph('1. INTRODUCTION')
add_paragraph('2. CONCEPT EXPLORATION')
add_paragraph('3. PROJECT PLANNING AND TEAM ORGANISATION')
add_paragraph('4. ITERATIVE DESIGN AND DEVELOPMENT')
add_paragraph('5. IMPLEMENTATION')
add_paragraph('6. RESULTS AND DISCUSSION')
add_paragraph('7. TEAM REFLECTION AND LEARNING OUTCOMES')
add_paragraph('8. CONCLUSION AND FUTURE SCOPE')
doc.add_page_break()

# Chapters
add_heading('CHAPTER 1: INTRODUCTION', level=1)
add_heading('1.1 Background', level=2)
add_paragraph('Healthcare diagnostics increasingly rely on data-driven systems to improve accuracy and speed. Stroke remains a leading cause of mortality, while brain tumors require early and precise localization for effective treatment. Combining structured patient data analysis with medical imaging provides a holistic AI-assisted diagnostic platform.')
add_heading('1.2 Driving Question', level=2)
add_paragraph('Can we reliably predict stroke risk from clinical records and localize brain tumors in MRI scans using machine learning, and can we make these predictions explainable for medical professionals?')
add_heading('1.3 Objectives', level=2)
add_paragraph('- To collect and preprocess a clinical dataset for stroke risk and an MRI dataset for brain tumors.')
add_paragraph('- To design and train a Random Forest model for stroke prediction and a MobileNet CNN for tumor detection.')
add_paragraph('- To integrate Grad-CAM for visual explainability of CNN predictions.')
add_paragraph('- To deploy the models in an interactive web application.')
add_heading('1.4 Scope and Limitations', level=2)
add_paragraph('The platform is designed for research and educational purposes. It relies on limited open-source datasets (e.g., Kaggle) and may not generalize to diverse clinical environments without further validation.')

add_heading('CHAPTER 2: CONCEPT EXPLORATION', level=1)
add_heading('2.1 Related Approaches', level=2)
add_paragraph('Prior studies utilize SVMs and Logistic Regression for stroke risk, but tree-based ensembles like Random Forest offer better handling of non-linear clinical features. For MRI analysis, VGG16 and ResNet are common, but MobileNetV3 was chosen for its lightweight architecture suitable for real-time web deployment.')

add_heading('CHAPTER 3: PROJECT PLANNING AND TEAM ORGANISATION', level=1)
add_heading('3.1 Requirements', level=2)
add_paragraph('Hardware: Standard CPU/GPU for training. Software: Python, PyTorch, Scikit-learn, OpenCV, Flask. Datasets include Brain MRI Images for tumor detection and clinical data for stroke risk.')

add_heading('CHAPTER 4: ITERATIVE DESIGN AND DEVELOPMENT', level=1)
add_heading('4.1 System Architecture', level=2)
add_paragraph('The system consists of a Flask backend receiving user inputs (clinical forms or MRI uploads). Forms are routed to the Scikit-learn RF model. Images are preprocessed via OpenCV, analyzed by the PyTorch MobileNetV3 model, and Grad-CAM heatmaps are generated for explainability.')
add_heading('4.4 Final Approach', level=2)
add_paragraph('For Stroke Risk, Random Forest with 100 estimators was chosen. For Brain Tumor Detection, MobileNetV3 small with a modified classifier head was used, combined with a custom Grad-CAM hook for activation mapping.')

add_heading('CHAPTER 5: IMPLEMENTATION', level=1)
add_heading('5.1 Module Description', level=2)
add_paragraph('1. Stroke Predictor: Parses patient data and outputs risk percentage and recommendations. \n2. Tumor Detector: Decodes images, computes bounding boxes, and generates heatmaps. \n3. Web Interface: Flask templates with responsive design.')

add_heading('CHAPTER 6: RESULTS AND DISCUSSION', level=1)
add_heading('6.1 Evaluation Metrics', level=2)
add_paragraph('Accuracy, Precision, Recall for both models. Grad-CAM visualizations were assessed qualitatively for bounding box accuracy around tumor regions.')

add_heading('CHAPTER 7: TEAM REFLECTION AND LEARNING OUTCOMES', level=1)
add_paragraph('The team learned to integrate two distinct paradigms (classical ML and deep learning) into a single cohesive application. Challenges included tensor mismatch during PyTorch model deployment and properly aligning Grad-CAM heatmaps with original image dimensions.')

add_heading('CHAPTER 8: CONCLUSION AND FUTURE SCOPE', level=1)
add_paragraph('The Medical AI Platform successfully demonstrates real-time stroke risk and brain tumor prediction. Future work includes expanding the datasets and containerizing the application using Docker for broader deployment.')

doc.save('Project_Documentation_Report.docx')
print('Generated successfully!')
