import easyocr

reader = easyocr.Reader(['ko', 'en'])

def extract_text(image):
    results = reader.readtext(image)

    text_list = []
    boxes = []

    for (bbox, text, prob) in results:
        text_list.append(text)
        boxes.append((bbox, text, prob))

    return text_list, boxes