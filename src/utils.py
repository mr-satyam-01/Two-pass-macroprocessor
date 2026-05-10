def read_file(filepath):
    try:
        with open(filepath, 'r') as f:
            return f.read()
    except Exception as e:
        return ""

def write_file(filepath, content):
    try:
        with open(filepath, 'w') as f:
            f.write(content)
        return True
    except Exception as e:
        return False
