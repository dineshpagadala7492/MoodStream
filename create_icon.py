import struct

def create_dummy_ico(filename):
    # A 16x16 red square placeholder icon in true standard ICO format
    # This prevents pyinstaller from crashing if the custom icon doesn't exist.
    # Dimensions
    width = 16
    height = 16

    # BMP Header info (for ICO)
    # The image is stored as a DIB (Device Independent Bitmap) in the icon
    # Header size (40), Width (16), Height (32 - ICO DIB height is double)
    headers = struct.pack('<IIIHHIIIIII', 
        40, width, height * 2, 1, 32, 0, width * height * 4, 0, 0, 0, 0
    )

    # Pixel data (16x16 red pixels: BGRA = 0x0000FF00 -> wait, BGRA = B=0,G=0,R=255,A=255 -> 0, 0, 255, 255)
    pixel = bytes([0, 0, 255, 255])
    pixels = pixel * width * height

    # AND mask (1 bit per pixel, 0 = opaque, 1 = transparent, padded to 32-bit boundary)
    # 16 pixels * 1 bit = 16 bits = 2 bytes. Needs to align to 4 bytes. So 4 bytes per row.
    and_mask_row = bytes([0, 0, 0, 0])
    and_mask = and_mask_row * height

    image_data = headers + pixels + and_mask

    # ICONDIR structure
    # Reserved (0), Type (1 = ICO), Count (1)
    icondir = struct.pack('<HHH', 0, 1, 1)

    # ICONDIRENTRY structure
    # Width (16), Height (16), ColorCount (0), Reserved (0), Planes (1), BitCount (32), BytesInRes (len(image_data)), ImageOffset (22)
    entry = struct.pack('<BBBBHHII', width, height, 0, 0, 1, 32, len(image_data), 22)

    with open(filename, 'wb') as f:
        f.write(icondir)
        f.write(entry)
        f.write(image_data)

if __name__ == "__main__":
    create_dummy_ico('app_icon.ico')
    print("Placeholder icon 'app_icon.ico' created.")
