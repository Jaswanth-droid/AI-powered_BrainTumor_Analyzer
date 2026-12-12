import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms, models
from PIL import Image
import numpy as np
import cv2
import sys
import os

class MobileNetGradCAM(nn.Module):
    def __init__(self):
        super(MobileNetGradCAM, self).__init__()
        self.mobilenet = models.mobilenet_v3_small()
        num_ftrs = self.mobilenet.classifier[3].in_features
        self.mobilenet.classifier[3] = nn.Linear(num_ftrs, 2)
        
        self.gradients = None
        self.activations = None

    def activations_hook(self, grad):
        self.gradients = grad

    def forward(self, x):
        x = self.mobilenet.features(x)
        
        if x.requires_grad:
            x.register_hook(self.activations_hook)
        self.activations = x
        
        x = self.mobilenet.avgpool(x)
        x = torch.flatten(x, 1)
        x = self.mobilenet.classifier(x)
        return x

    def get_activations_gradient(self):
        return self.gradients
    
    def get_activations(self, x):
        return self.activations

def load_tumor_model(model_path='saved_models/brain_tumor_best.pth'):
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found at '{model_path}'. Run train_disease.py first.")
    
    model = MobileNetGradCAM()
    state_dict = torch.load(model_path, map_location=torch.device('cpu'))
    
    new_state_dict = {}
    for k, v in state_dict.items():
        if not k.startswith('mobilenet.'):
            new_state_dict['mobilenet.' + k] = v
        else:
            new_state_dict[k] = v
            
    model.load_state_dict(new_state_dict)
    model.eval()
    return model

def detect_and_localize_tumor(image_path, model_path='saved_models/brain_tumor_best.pth', output_dir='.'):
    """
    Performs complete tumor detection and localization:
    - Detects whether a brain tumor is present with confidence score
    - Localizes the tumor region using Grad-CAM class activation
    - Extracts precise bounding boxes (x, y, w, h) and contours around the tumor
    - Generates and saves visual detection results:
        1. tumor_detection_output.jpg (Bounding box + detection tag)
        2. heatmap_output.jpg (Grad-CAM thermal heatmap)
        3. tumor_detection_panel.jpg (Side-by-side comprehensive diagnostic panel)
    """
    if image_path.startswith('http://') or image_path.startswith('https://'):
        import urllib.request
        print(f"Downloading image from {image_path}...")
        temp_image_path = 'temp_downloaded_image.jpg'
        urllib.request.urlretrieve(image_path, temp_image_path)
        image_path = temp_image_path

    if not os.path.exists(image_path):
        print(f"Error: Image '{image_path}' not found.")
        return None

    # Load and preprocess image
    original_img_bgr = cv2.imread(image_path)
    if original_img_bgr is None:
        print(f"Error: Unable to read image '{image_path}'.")
        return None
        
    orig_h, orig_w = original_img_bgr.shape[:2]
    
    # Preprocessing for MobileNet
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    img_rgb = cv2.cvtColor(original_img_bgr, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(img_rgb)
    img_tensor = transform(pil_img).unsqueeze(0)
    img_tensor.requires_grad = True

    model = load_tumor_model(model_path)
    
    # Model inference
    output = model(img_tensor)
    probabilities = F.softmax(output, dim=1)[0]
    pred_class = output.argmax(dim=1).item()
    
    tumor_prob = probabilities[1].item() * 100
    normal_prob = probabilities[0].item() * 100
    is_tumor_detected = (pred_class == 1)
    
    result = {
        'tumor_detected': is_tumor_detected,
        'tumor_confidence': tumor_prob,
        'normal_confidence': normal_prob,
        'bounding_boxes': [],
        'heatmaps': {}
    }

    print("\n" + "="*50)
    print("        BRAIN TUMOR DETECTION & LOCALIZATION")
    print("="*50)
    if is_tumor_detected:
        print(f" STATUS: [TUMOR DETECTED]")
        print(f" CONFIDENCE: {tumor_prob:.2f}% (Normal: {normal_prob:.2f}%)")
    else:
        print(f" STATUS: [NORMAL / NO TUMOR DETECTED]")
        print(f" CONFIDENCE: {normal_prob:.2f}% (Tumor: {tumor_prob:.2f}%)")
    print("="*50)

    # Compute Grad-CAM for localization
    model.zero_grad()
    target_score = output[0, 1]  # Target class = Tumor (1)
    target_score.backward(retain_graph=True)
    
    gradients = model.get_activations_gradient()
    pooled_gradients = torch.mean(gradients, dim=[0, 2, 3])
    activations = model.get_activations(img_tensor).detach()
    
    for i in range(activations.size(1)):
        activations[:, i, :, :] *= pooled_gradients[i]
        
    cam = torch.mean(activations, dim=1).squeeze()
    cam = F.relu(cam)
    if torch.max(cam) > 0:
        cam /= torch.max(cam)
    cam_np = cam.cpu().numpy()
    
    # Resize heatmap to original image resolution
    heatmap_resized = cv2.resize(cam_np, (orig_w, orig_h))
    heatmap_uint8 = np.uint8(255 * heatmap_resized)
    heatmap_color = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
    
    # Create superimposed heatmap overlay
    superimposed_img = cv2.addWeighted(original_img_bgr, 0.6, heatmap_color, 0.4, 0)
    
    # Bounding Box Extraction via Intracranial Lesion Isolation & Pathology Saliency
    detection_canvas = original_img_bgr.copy()
    gray = cv2.cvtColor(original_img_bgr, cv2.COLOR_BGR2GRAY)
    valid_boxes = []

    if is_tumor_detected:
        # 1. Skull Stripping / Brain Parenchyma Extraction Mask
        _, bg_mask = cv2.threshold(gray, 25, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(bg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        brain_mask = np.zeros((orig_h, orig_w), dtype=np.uint8)
        
        if contours:
            contours = sorted(contours, key=cv2.contourArea, reverse=True)
            # Largest contour is the head/brain
            cv2.drawContours(brain_mask, [contours[0]], -1, 255, thickness=cv2.FILLED)
            # Erode outer skull/scalp ring (5% margin) to eliminate outer skull contrast artifacts
            erode_k = max(9, int(min(orig_h, orig_w) * 0.05))
            if erode_k % 2 == 0:
                erode_k += 1
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (erode_k, erode_k))
            brain_mask = cv2.erode(brain_mask, kernel, iterations=1)
        else:
            brain_mask = np.ones((orig_h, orig_w), dtype=np.uint8) * 255

        # Mask out scout thumbnail insets in corners if present
        brain_mask[int(orig_h * 0.68):, 0:int(orig_w * 0.35)] = 0

        # 2. Extract Focal Lesion inside Intracranial Parenchyma
        parenchyma_pixels = gray[brain_mask > 0]
        if len(parenchyma_pixels) > 0:
            p_mean = np.mean(parenchyma_pixels)
            p_std = np.std(parenchyma_pixels)
            
            # Contrast thresholding for hyperintense/enhancing tumor masses
            high_intensity_thresh = int(min(240, p_mean + 1.45 * p_std))
            masked_gray = cv2.bitwise_and(gray, gray, mask=brain_mask)
            _, lesion_bin = cv2.threshold(masked_gray, high_intensity_thresh, 255, cv2.THRESH_BINARY)
            
            # Morphological cleanup
            lesion_bin = cv2.morphologyEx(lesion_bin, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
            lesion_bin = cv2.morphologyEx(lesion_bin, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
            
            l_contours, _ = cv2.findContours(lesion_bin, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            candidates = []
            min_area = 0.002 * (orig_h * orig_w)
            
            for c in l_contours:
                area = cv2.contourArea(c)
                peri = cv2.arcLength(c, True)
                if peri == 0 or area < min_area:
                    continue
                circ = 4 * np.pi * (area / (peri * peri))
                bx, by, bw, bh = cv2.boundingRect(c)
                aspect = float(bw) / max(1, bh)
                
                # Filter out long thin edge artifacts, prioritize compact solid masses
                if 0.35 <= aspect <= 2.8 and circ >= 0.20:
                    mean_int = np.mean(gray[by:by+bh, bx:bx+bw])
                    cam_score = np.mean(cam_np[by:by+bh, bx:bx+bw])
                    score = area * circ * (mean_int / 255.0) + (cam_score * 500)
                    candidates.append((score, bx, by, bw, bh, area))
            
            candidates.sort(key=lambda item: item[0], reverse=True)
            
            for (_, bx, by, bw, bh, barea) in candidates[:2]:
                pad = int(min(orig_w, orig_h) * 0.02) + 6
                x_pad = max(0, bx - pad)
                y_pad = max(0, by - pad)
                w_pad = min(orig_w - x_pad, bw + 2 * pad)
                h_pad = min(orig_h - y_pad, bh + 2 * pad)
                valid_boxes.append((x_pad, y_pad, w_pad, h_pad, barea))

        # Fallback to brain-masked Grad-CAM core if no hyperintense mass contour was found
        if not valid_boxes:
            cam_masked = cam_np * (brain_mask / 255.0)
            cam_uint8_masked = np.uint8(255 * cam_masked)
            if np.max(cam_uint8_masked) > 70:
                _, c_thresh = cv2.threshold(cam_uint8_masked, int(0.55 * np.max(cam_uint8_masked)), 255, cv2.THRESH_BINARY)
                c_contours, _ = cv2.findContours(c_thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                for c in c_contours:
                    area = cv2.contourArea(c)
                    if area >= 0.005 * (orig_h * orig_w):
                        bx, by, bw, bh = cv2.boundingRect(c)
                        pad = 8
                        valid_boxes.append((max(0, bx - pad), max(0, by - pad), min(orig_w - bx, bw + 2 * pad), min(orig_h - by, bh + 2 * pad), area))

        result['bounding_boxes'] = valid_boxes
        
        print(f"\n[+] Localized {len(valid_boxes)} tumor region(s):")
        for idx, (bx, by, bw, bh, barea) in enumerate(valid_boxes, 1):
            cx, cy = bx + bw // 2, by + bh // 2
            print(f"  - Region #{idx}: Bounding Box [x={bx}, y={by}, w={bw}, h={bh}] | Center=({cx}, {cy}) | Area={int(barea)} px")
            
            # Draw Bounding Box (Bright Red with thick visible stroke)
            cv2.rectangle(detection_canvas, (bx, by), (bx + bw, by + bh), (0, 0, 255), 3)
            
            # Draw Center Target marker
            cv2.drawMarker(detection_canvas, (cx, cy), (0, 255, 255), cv2.MARKER_CROSS, 16, 2)
            
            # Draw Label Tag
            label = f"TUMOR: {tumor_prob:.1f}%"
            (label_w, label_h), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(detection_canvas, (bx, max(0, by - label_h - 10)), (bx + label_w + 10, by), (0, 0, 255), -1)
            cv2.putText(detection_canvas, label, (bx + 5, by - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
        render_ascii_localization_grid(orig_w, orig_h, valid_boxes)
    else:
        # Normal scan - add clear green badge
        badge = f"NORMAL (NO TUMOR): {normal_prob:.1f}%"
        (bw, bh), _ = cv2.getTextSize(badge, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.rectangle(detection_canvas, (10, 10), (10 + bw + 15, 10 + bh + 15), (0, 180, 0), -1)
        cv2.putText(detection_canvas, badge, (18, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # Save output image (Exact original image + bounding box on cancerous region)
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate clean output name based on input filename
    input_base = os.path.splitext(os.path.basename(image_path))[0]
    specific_out_path = os.path.join(output_dir, f"output_{input_base}.jpg")
    default_out_path = os.path.join(output_dir, "tumor_detection_output.jpg")
    heatmap_path = os.path.join(output_dir, "heatmap_output.jpg")
    panel_path = os.path.join(output_dir, "tumor_detection_panel.jpg")
    
    # Save the exact image with bounding box
    cv2.imwrite(default_out_path, detection_canvas)
    cv2.imwrite(specific_out_path, detection_canvas)
    cv2.imwrite(heatmap_path, superimposed_img)
    
    # Generate 3-panel Diagnostic Comparison Image (Original | Grad-CAM Heatmap | Bounding Box Detection)
    panel_h = 300
    orig_scaled = cv2.resize(original_img_bgr, (int(orig_w * panel_h / orig_h), panel_h))
    heat_scaled = cv2.resize(superimposed_img, (int(orig_w * panel_h / orig_h), panel_h))
    det_scaled = cv2.resize(detection_canvas, (int(orig_w * panel_h / orig_h), panel_h))
    
    # Add title headers to each panel
    cv2.putText(orig_scaled, "1. Original Input", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(heat_scaled, "2. Heatmap Localization", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(det_scaled, "3. Bounding Box Output", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    panel_img = np.hstack([orig_scaled, heat_scaled, det_scaled])
    cv2.imwrite(panel_path, panel_img)
    
    # Render in-terminal TrueColor preview
    render_terminal_image(detection_canvas, target_width=52)
    
    print("\n Saved output files:")
    print(f"  [+] Exact Input Image + Bounding Box -> '{default_out_path}' & '{specific_out_path}'")
    print(f"  [+] Heatmap Overlay                  -> '{heatmap_path}'")
    print(f"  [+] Diagnostic 3-Panel               -> '{panel_path}'")
    print("="*50 + "\n")
    
    return result

def render_ascii_localization_grid(orig_w, orig_h, boxes, grid_w=32, grid_h=12):
    """
    Renders an ASCII spatial bounding box map of the scan directly in the terminal.
    """
    grid = [['.' for _ in range(grid_w)] for _ in range(grid_h)]
    
    # Draw brain boundary circle
    cy, cx = grid_h // 2, grid_w // 2
    ry, rx = grid_h // 2 - 1, grid_w // 2 - 2
    for y in range(grid_h):
        for x in range(grid_w):
            if ((x - cx)**2 / (rx**2) + (y - cy)**2 / (ry**2)) <= 1.0:
                grid[y][x] = ' '
    
    # Draw bounding boxes
    for (bx, by, bw, bh, _) in boxes:
        gx1 = max(0, min(grid_w - 1, int((bx / orig_w) * grid_w)))
        gy1 = max(0, min(grid_h - 1, int((by / orig_h) * grid_h)))
        gx2 = max(0, min(grid_w - 1, int(((bx + bw) / orig_w) * grid_w)))
        gy2 = max(0, min(grid_h - 1, int(((by + bh) / orig_h) * grid_h)))
        
        for y in range(gy1, gy2 + 1):
            for x in range(gx1, gx2 + 1):
                if y == gy1 or y == gy2 or x == gx1 or x == gx2:
                    grid[y][x] = '#'
                else:
                    grid[y][x] = 'X'
                    
        # Mark center
        gcx = (gx1 + gx2) // 2
        gcy = (gy1 + gy2) // 2
        grid[gcy][gcx] = '+'

    print("\n[+] TERMINAL SPATIAL LOCALIZATION MAP (SCAN VIEW):")
    print("    +" + "-" * grid_w + "+")
    for row in grid:
        print("    |" + "".join(row) + "|")
    print("    +" + "-" * grid_w + "+")
    print("    Legend: [X/#] = Tumor Bounding Box | [+] = Lesion Center | [.] = Background\n")

def render_terminal_image(img_bgr, target_width=50):
    """
    Renders a TrueColor ANSI image directly in the terminal console.
    """
    try:
        if sys.platform == 'win32':
            import sys
            sys.stdout.reconfigure(encoding='utf-8')
        
        h, w = img_bgr.shape[:2]
        target_height = int((h / w) * (target_width * 0.55))
        if target_height % 2 != 0:
            target_height += 1
        resized = cv2.resize(img_bgr, (target_width, target_height))
        
        for y in range(0, target_height, 2):
            line = []
            for x in range(target_width):
                top_b, top_g, top_r = resized[y, x]
                bot_b, bot_g, bot_r = resized[y+1, x] if y+1 < target_height else (0,0,0)
                line.append(f"\033[38;2;{top_r};{top_g};{top_b}m\033[48;2;{bot_r};{bot_g};{bot_b}m▀\033[0m")
            print("".join(line))
    except Exception as e:
        pass

def process_input(target_path, auto_show=False):
    if not os.path.exists(target_path) and not (target_path.startswith('http://') or target_path.startswith('https://')):
        print(f"\n[-] Error: '{target_path}' not found.")
        print("    Tip: If your path has spaces, make sure it points to a valid file or folder.\n")
        return

    # If input is a directory, process all scans in batch mode
    if os.path.isdir(target_path):
        valid_exts = ('.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff')
        image_files = [f for f in os.listdir(target_path) if f.lower().endswith(valid_exts)]
        if not image_files:
            print(f"[-] No image files found in directory: '{target_path}'")
            return
            
        print("\n" + "="*60)
        print(f"  BATCH TUMOR DETECTION: Processing {len(image_files)} scans in '{target_path}'")
        print("="*60)
        
        batch_out_dir = os.path.join(target_path, "detection_results")
        os.makedirs(batch_out_dir, exist_ok=True)
        
        tumor_count = 0
        normal_count = 0
        
        for idx, img_name in enumerate(image_files, 1):
            img_full_path = os.path.join(target_path, img_name)
            print(f"\n[{idx}/{len(image_files)}] Processing: {img_name}")
            res = detect_and_localize_tumor(img_full_path, output_dir=batch_out_dir)
            if res:
                if res['tumor_detected']:
                    tumor_count += 1
                else:
                    normal_count += 1
                    
        print("\n" + "="*60)
        print("                 BATCH PROCESSING SUMMARY")
        print("="*60)
        print(f"  Total Scans Processed : {len(image_files)}")
        print(f"  Tumor Detected        : {tumor_count}")
        print(f"  Normal (No Tumor)     : {normal_count}")
        print(f"  All Results Saved in  : '{batch_out_dir}'")
        print("="*60 + "\n")
        return

    # Single Image file
    res = detect_and_localize_tumor(target_path)
    if auto_show and res is not None:
        if sys.platform == 'win32':
            os.system("start tumor_detection_panel.jpg")
        else:
            os.system("xdg-open tumor_detection_panel.jpg 2>/dev/null || open tumor_detection_panel.jpg")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python detect_tumor.py <path_to_image_or_folder> [--show]")
        print("Examples:")
        print('  python detect_tumor.py data/brain_tumor/yes/Y1.jpg')
        print('  python detect_tumor.py "data/brain_tumor/no/1 no.jpeg"')
        print('  python detect_tumor.py data/brain_tumor/yes')
    else:
        auto_show = "--show" in sys.argv or "-s" in sys.argv
        # Join unquoted path arguments containing spaces
        path_args = [arg for arg in sys.argv[1:] if arg not in ("--show", "-s")]
        joined_path = " ".join(path_args).strip("\"'")
        
        process_input(joined_path, auto_show=auto_show)


