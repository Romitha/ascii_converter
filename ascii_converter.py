from PIL import Image, ImageDraw, ImageFont, ImageEnhance 

def save_ascii_as_image(ascii_art, output_path, font_size=4):
    """
    Renders the ASCII art text onto a black image canvas and saves it as JPG.
    Includes robust font loading and size control.
    """
    
    # 1. Configuration and Robust Font Loading
    
    # List of common monospaced fonts to try
    font_names_to_try = [
        "Courier New.ttf", "Consolas.ttf", "Courier.ttf", 
        "Monaco.ttf", "DejaVuSansMono.ttf"
    ]
    
    font = None
    # === Windows Specific Font Path Trial ===
    # Try direct path for guaranteed success on most Windows systems
    windows_font_path = "C:/Windows/Fonts/consola.ttf" 
    try:
        font = ImageFont.truetype(windows_font_path, font_size)
        print(f"Success: Loaded font from path '{windows_font_path}' at size {font_size}")
    except IOError:
        # Fallback to system search if direct path fails
        for font_name in font_names_to_try:
            try:
                font = ImageFont.truetype(font_name, font_size)
                print(f"Success: Loaded font '{font_name}' at size {font_size}")
                break
            except IOError:
                continue
    
    # If no font was found, use the default PIL font
    if font is None:
        print(f"Warning: Could not load any monospaced font. Using default PIL font (size {font_size} ignored).")
        font = ImageFont.load_default()
        estimated_font_size = 10 
    else:
        estimated_font_size = font_size # Use the successfully loaded size
    # 2. Get Text Dimensions
    
    lines = ascii_art.split('\n')
    max_line_width = max(len(line) for line in lines)

    temp_draw = ImageDraw.Draw(Image.new("RGB", (1, 1)))

    try:
        # Measure the bounding box of a single character 'W'
        bbox = temp_draw.textbbox((0, 0), "W", font=font)
        char_w = bbox[2] - bbox[0]
        char_h = bbox[3] - bbox[1]
    except Exception as e:
        # This fallback is for when text measurement fails
        print(f"Critical Error during text measurement: {e}. Estimating dimensions.")
        char_w = estimated_font_size * 0.6 
        char_h = estimated_font_size * 1.2

    # Calculate required image size
    img_width = max_line_width * char_w
    img_height = len(lines) * char_h
    
    # 3. Create the Canvas and Draw
    # Add a small 2-pixel border for padding (optional, but good practice)
    padding = 2 
    final_width = int(img_width) + 2 * padding
    final_height = int(img_height) + 2 * padding
    
    img = Image.new('RGB', (final_width, final_height), color='black')
    d = ImageDraw.Draw(img)
    
    # Draw text starting at the padding offset
    d.text((padding, padding), ascii_art, fill='white', font=font) 
    
    # 4. Save the Image
    img.save(output_path, 'JPEG', quality=95)
    print(f"✓ ASCII art successfully rendered and saved as image: {output_path} (JPEG)")

    return final_width, final_height # Return size for optional resizing


def image_to_ascii_optimized(image_path, width=100, char_aspect_ratio=0.43):
    """
    Optimized ASCII art converter with finer detail, better contrast,
    and a more accurate aspect ratio correction.
    """
    # 1. More Granular ASCII characters from darkest to lightest
    # This set offers better detail mapping than the original 12 characters.
    ASCII_CHARS = '@%#*+=-:. ' 
    
    # Using a fuller set:
    # ASCII_CHARS = 'MNOH$@#WKB0GPYX653E2S?*+^:-,._ ' # A much richer set (darkest to lightest)

    # Note: If you want to match the style of the first image more closely, 
    # use a very full and diverse set like the one below, and adjust contrast.
    ASCII_CHARS = "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\|()1{}[]?-_+~<>i!lI;:,^`'. "[::-1] 
    # [::-1] reverses the list so it goes from darkest (highest density) to lightest (lowest density)
    
    # Open image
    try:
        img = Image.open(image_path)
    except FileNotFoundError:
        return f"Error: Image file not found at {image_path}"
    
    # 2. Pre-processing: Enhance and Grayscale
    
    # Convert to grayscale first for more stable enhancement
    img = img.convert('L')
    
    # Enhance contrast (2.0 was quite high; 1.5-1.7 is often better for detail)
    enhancer_c = ImageEnhance.Contrast(img)
    img = enhancer_c.enhance(1.7)
    
    # Enhance sharpness for crisper edges
    enhancer_s = ImageEnhance.Sharpness(img)
    img = enhancer_s.enhance(1.2) # Less aggressive than 1.5
    
    # 3. Calculate New Dimensions and Resize
    
    # Calculate aspect ratio
    original_aspect = img.height / img.width
    
    # Adjust for non-square font characters:
    # Typical terminal characters are about 2x to 2.5x taller than wide.
    # The 'char_aspect_ratio' (default 0.43) is the width/height ratio of a character.
    # We divide by this ratio to correct the image height.
    height = int(width * original_aspect * char_aspect_ratio)
    
    # Resize image
    img = img.resize((width, height))
    
    # 4. Convert Pixels to ASCII
    
    pixels = img.getdata()
    ascii_str = ''
    num_chars = len(ASCII_CHARS)
    
    for pixel_value in pixels:
        # Map 0 (black) - 255 (white) to the character set index (0 to num_chars-1)
        # The darkest characters are at the beginning of the list.
        index = int(pixel_value * num_chars / 256)
        ascii_str += ASCII_CHARS[index]
    
    # 5. Format with Line Breaks
    ascii_lines = [ascii_str[i:i+width] for i in range(0, len(ascii_str), width)]
    ascii_art = '\n'.join(ascii_lines)
    
    return ascii_art

# === USAGE EXAMPLE (UPDATED) ===
def convert_and_save(image_path, output_file='ascii_art_optimized.txt', width=100, char_aspect_ratio=0.43):
    """
    Convert image and save to file with optimization parameters.
    """
    print(f"Converting image to ASCII art (Width: {width}, Ratio: {char_aspect_ratio})...")
    ascii_art = image_to_ascii_optimized(image_path, width, char_aspect_ratio)
    
    if ascii_art.startswith("Error"):
        print(ascii_art)
        return

    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(ascii_art)
    
    print(f"✓ ASCII art saved to {output_file}!")
    print("\nPreview (Partial):")
    # Print the first 20 lines for a quick preview
    print('\n'.join(ascii_art.splitlines()))
    
    return ascii_art

# Run the converter with refined parameters
if __name__ == "__main__":
    # Ensure 'janith.jpg' is in the same directory as the script
    image_path = 'janith.jpg'
    # *** CHANGE THIS: Reduce width for a smaller, clearer FB post image ***
    # Width=80 is a good balance for visibility and detail.
    ASCII_ART_WIDTH = 80 
    
    # Try different widths and aspect ratios to find what looks best for your font/terminal
    convert_and_save(image_path, width=120, char_aspect_ratio=0.43)
    # === USAGE EXAMPLE INTEGRATION ===
    # Assume you run the optimization function first to get the ASCII string

    # 1. Get the optimized ASCII art string (Re-using the previous function)
    # (Paste your image_to_ascii_optimized function here, or import it)
    # For this example, let's assume we read the content from the saved .txt file

    # Read the generated text file
    try:
        with open('ascii_art_optimized.txt', 'r', encoding='utf-8') as f:
            final_ascii_art = f.read()
    except FileNotFoundError:
        print("Error: Run the optimization script first to create 'ascii_art_optimized.txt'.")
        final_ascii_art = None

    # 2. Render and Save the JPG
    if final_ascii_art:
        # *** CHANGE THIS: Use a controllable font size ***
        # Font size 2 is likely too small. Try 4 or 6.
        FONT_SIZE_PX = 2 
        
        save_ascii_as_image(
            ascii_art=final_ascii_art, 
            output_path='janith_ascii_art_fb.jpg', 
            font_size=FONT_SIZE_PX 
        )