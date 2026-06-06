import cv2
import numpy as np

def draw_classified_boxes(image, word_statuses):
    """
    Draw colored boxes on image based on classification status
    - Red: Haram
    - Yellow: Doubtful  
    - Green: Halal
    """
    img = image.copy()
    
    # Color mapping
    colors = {
        'haram': (0, 0, 255),      # Red (BGR format)
        'doubtful': (0, 255, 255),  # Yellow
        'halal': (0, 255, 0)        # Green
    }
    
    for item in word_statuses:
        box = item['box']
        status = item['status']
        word = item['word']
        
        if box is None:
            continue
            
        # Convert box points to integers
        points = np.array(box, dtype=np.int32)
        
        # Draw polygon
        cv2.polylines(img, [points], isClosed=True, color=colors[status], thickness=2)
        
        # Add label background
        x_min = int(min(points[:, 0]))
        y_min = int(min(points[:, 1]))
        
        # Put text label above the box
        label = f"{status.upper()}: {word}"
        font_scale = 0.5
        thickness = 1
        (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
        
        # Draw background rectangle for text
        cv2.rectangle(img, (x_min, y_min - text_h - 5), (x_min + text_w, y_min), colors[status], -1)
        
        # Draw text
        cv2.putText(img, label, (x_min, y_min - 3), cv2.FONT_HERSHEY_SIMPLEX, 
                    font_scale, (255, 255, 255), thickness)
    
    return img

# Keep your existing draw_boxes function if needed
def draw_boxes(image, ocr_boxes):
    """Original function to draw all OCR boxes"""
    img = image.copy()
    for (bbox, text, prob) in ocr_boxes:
        points = np.array(bbox, dtype=np.int32)
        cv2.polylines(img, [points], isClosed=True, color=(0, 255, 0), thickness=2)
    return img