import io

def decode_transcript(data):
    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        raise ValueError("File is not UTF-8 encoded")
    
    if not text.strip():
        raise ValueError("File is empty")
    
    return text.replace('\r\n', '\n').replace('\r', '\n')
