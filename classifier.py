from database import check_ingredient, is_common_word
import re

def classify(text_list, logo_detected=False):
    status = "halal"
    reasons = []

    for word in text_list:
        cleaned_word = re.sub(r'[^\w\s]', '', word)
        cleaned_word = cleaned_word.lower().strip()
        
        if not cleaned_word:
            continue
        
        # Skip common non-ingredient words
        if is_common_word(cleaned_word):
            continue
            
        result = check_ingredient(cleaned_word)

        if result == "haram":
            status = "haram"
            reasons.append(f"Haram ingredient found: {word}")

        elif result == "doubtful" and status != "haram":
            status = "doubtful"
            reasons.append(f"Doubtful ingredient: {cleaned_word}")

    if logo_detected:
        reasons.append("Halal logo detected")

    return status, reasons

def classify_with_boxes(text_list, logo_detected=False, ocr_boxes=None):
    """
    Returns:
        status: overall status (halal/haram/doubtful)
        reasons: list of reasons
        word_statuses: list of dicts [{'word': 'pork', 'status': 'haram', 'box': bbox}, ...]
    """
    overall_status = "halal"
    reasons = []
    word_statuses = []
    
    # Match each word with its bounding box
    for idx, word in enumerate(text_list):
        cleaned_word = re.sub(r'[^\w\s]', '', word)
        cleaned_word = cleaned_word.lower().strip()
        
        if not cleaned_word:
            continue
        
        # Skip common non-ingredient words
        if is_common_word(cleaned_word):
            continue
            
        result = check_ingredient(cleaned_word)
        
        # Get the bounding box for this word if available
        box = None
        if ocr_boxes and idx < len(ocr_boxes):
            box = ocr_boxes[idx][0]  # Extract just the bbox coordinates
        
        # Only add to word_statuses if it's classified (not unknown)
        if result in ["haram", "doubtful", "halal"]:
            word_statuses.append({
                'word': word,
                'cleaned_word': cleaned_word,
                'status': result,
                'box': box
            })
        
        # Update overall status
        if result == "haram":
            overall_status = "haram"
            reasons.append(f"Haram ingredient found: {word}")
            
        elif result == "doubtful" and overall_status != "haram":
            overall_status = "doubtful"
            reasons.append(f"Doubtful ingredient: {cleaned_word}")
    
    if logo_detected:
        reasons.append("Halal logo detected")
        # If you want logo to override everything (even haram), uncomment:
        # overall_status = "halal"
    
    return overall_status, reasons, word_statuses