from PIL import Image
from collections import Counter

def get_dominant_color(image_path, num_colors=3):
    image = Image.open(image_path)
    image = image.convert('RGB')
    image = image.resize((50, 50))      # Resize for speed
    pixels = list(image.getdata())
    counts = Counter(pixels)
    most_common = counts.most_common(num_colors)
    
    hex_colors = []
    for count in most_common:
        rgb = count[0]
        hex_color = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2])
        hex_colors.append(hex_color)
    
    return hex_colors

try:
    colors = get_dominant_color('logo.png')
    print("Dominant Colors:", colors)
except Exception as e:
    print(e)
