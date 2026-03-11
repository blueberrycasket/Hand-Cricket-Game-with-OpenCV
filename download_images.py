import os
import urllib.request
import ssl

# URLs for cricket bat and ball images (transparent PNG files)
# Using more reliable image sources
BAT_URL = "https://openclipart.org/download/282132/Cricket_Bat.svg"  # SVG file for better quality
BALL_URL = "https://openclipart.org/download/282131/Cricket_Ball.svg"  # SVG file for better quality

# Create images directory if it doesn't exist
if not os.path.exists('images'):
    os.makedirs('images')
    print("Created 'images' directory.")

# Function to download an image
def download_image(url, filename):
    try:
        # Create an SSL context that doesn't verify certificates
        context = ssl._create_unverified_context()
        
        # Download the image
        urllib.request.urlretrieve(url, filename)
        print(f"Downloaded {filename} successfully!")
        return True
    except Exception as e:
        print(f"Failed to download {filename}: {e}")
        return False

print("Note: This script works best with Python 3.11 or earlier")

# Download cricket bat image
print("Downloading cricket bat image...")
if not download_image(BAT_URL, 'images/cricket_bat.png'):
    print("Note: You'll need to manually add a cricket_bat.png file to the 'images' directory.")

# Download cricket ball image
print("Downloading cricket ball image...")
if not download_image(BALL_URL, 'images/cricket_ball.png'):
    print("Note: You'll need to manually add a cricket_ball.png file to the 'images' directory.")

print("\nNote: The downloaded images are placeholders. For better visuals, replace them with actual")
print("cricket bat and ball images with transparent backgrounds.") 