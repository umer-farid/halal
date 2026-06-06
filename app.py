import streamlit as st
import cv2
import numpy as np
from PIL import Image
import re

from ocr_engine import extract_text
from detector import detect_logo
from classifier import classify_with_boxes
from database import init_db, check_ingredient, is_common_word

init_db()

st.title("🥗 Halal Verify")

def draw_classified_boxes(image, word_statuses, logo_boxes=None):
    """
    Draw colored boxes on image based on classification status
    - Red: Haram
    - Yellow: Doubtful  
    - Green: Halal
    - Blue: Halal Logo (for certification marks)
    """
    img = image.copy()
    
    # Color mapping (BGR format for OpenCV)
    colors = {
        'haram': (0, 0, 255),      # Red
        'doubtful': (0, 255, 255),  # Yellow
        'halal': (0, 255, 0),        # Green
        'logo': (255, 0, 0)         # Blue for Halal logo
    }
    
    # Draw boxes for classified text words
    for item in word_statuses:
        box = item['box']
        status = item['status']
        word = item['word']
        
        if box is None:
            continue
            
        # Convert box points to integers
        points = np.array(box, dtype=np.int32)
        
        # Draw polygon (the bounding box)
        cv2.polylines(img, [points], isClosed=True, color=colors[status], thickness=2)
        
        # Add label background and text
        x_min = int(min(points[:, 0]))
        y_min = int(min(points[:, 1]))
        
        # Put text label above the box
        label = f"{status.upper()}: {word}"
        font_scale = 0.6
        thickness = 2
        (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
        
        # Draw background rectangle for text
        cv2.rectangle(img, (x_min, y_min - text_h - 8), (x_min + text_w + 4, y_min - 3), colors[status], -1)
        
        # Draw text in white
        cv2.putText(img, label, (x_min + 2, y_min - 5), cv2.FONT_HERSHEY_SIMPLEX, 
                    font_scale, (255, 255, 255), thickness)
    
    # Draw boxes for Halal logos
    if logo_boxes:
        for logo_box in logo_boxes:
            # logo_box format: (x1, y1, x2, y2, conf, cls)
            x1, y1, x2, y2, conf, cls = logo_box
            
            # Convert to integer coordinates
            x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
            
            # Draw rectangle around logo
            cv2.rectangle(img, (x1, y1), (x2, y2), colors['logo'], thickness=2)
            
            # Add label "HALAL LOGO" above the box
            label = f"HALAL LOGO ({conf:.2f})"
            font_scale = 0.6
            thickness = 2
            (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
            
            # Draw background rectangle for text
            cv2.rectangle(img, (x1, y1 - text_h - 8), (x1 + text_w + 4, y1 - 3), colors['logo'], -1)
            
            # Draw text in white
            cv2.putText(img, label, (x1 + 2, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 
                        font_scale, (255, 255, 255), thickness)
    
    return img


uploaded_file = st.file_uploader("Upload Food Image", type=["jpg", "png"])

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")
    image = np.array(image)

    st.image(image, caption="Input Image", use_column_width=True)

    # OCR
    with st.spinner("Extracting text from image..."):
        text_list, ocr_boxes = extract_text(image)

    # Logo detection
    with st.spinner("Detecting Halal logos..."):
        logo_boxes = detect_logo(image)
        logo_detected = len(logo_boxes) > 0
    
    # Display logo detection info
    if logo_detected:
        st.success(f"✅ Detected {len(logo_boxes)} Halal logo(s)")

    # Classification with individual word statuses
    with st.spinner("Classifying ingredients..."):
        status, reasons, word_statuses = classify_with_boxes(text_list, logo_detected, ocr_boxes)

    # Draw boxes on classified words AND logos
    output_img = draw_classified_boxes(image.copy(), word_statuses, logo_boxes)

    st.image(output_img, caption="Detected Halal/Haram/Doubtful Text & Logos", use_column_width=True)

    st.subheader("🧠 Extracted Text")
    st.write(text_list)
    
    # Debug: Show filtered words and ingredient analysis
    st.subheader("🔍 Ingredient Analysis")
    ingredients_found = []
    ignored_words = []
    
    for word in text_list:
        cleaned = re.sub(r'[^\w\s]', '', word).lower().strip()
        if cleaned:
            if is_common_word(cleaned):
                ignored_words.append(cleaned)
            else:
                ingredient_status = check_ingredient(cleaned)
                if ingredient_status != "unknown":
                    ingredients_found.append(f"{word} ({ingredient_status})")
    
    if ignored_words:
        st.write("🚫 Ignored (packaging words):", list(set(ignored_words)))
    if ingredients_found:
        st.write("✅ Ingredients analyzed:", ingredients_found)
    
    if not ingredients_found and not logo_detected:
        st.warning("⚠️ No known ingredients or halal logo detected. The product might still be halal, but we couldn't verify it.")

    st.subheader("📊 Final Result")
    # Display result with color
    if status.upper() == "HALAL":
        st.success(f"Status: {status.upper()} ✅")
    elif status.upper() == "HARAM":
        st.error(f"Status: {status.upper()} ❌")
    else:
        st.warning(f"Status: {status.upper()} ⚠️")

    st.subheader("📌 Reasons")
    for r in reasons:
        st.write("-", r)