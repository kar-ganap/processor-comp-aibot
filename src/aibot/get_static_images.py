from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import requests
from PIL import Image
from io import BytesIO
import os
import signal

def get_all_static_images(base_url):

    response = requests.get(base_url)

    # Parse the HTML content of the page using BeautifulSoup
    soup = BeautifulSoup(response.text, 'html.parser')

    absolute_urls = set()

    # Find all image elements
    images = soup.find_all('img')

    # Convert all image src attributes to absolute URLs
    for img in images:
        src = img.get('src')
        if src.endswith('.jpg') or src.endswith('.jpeg') or \
                src.endswith('.png') \
                or src.endswith('.bmp') or src.endswith('.tif') \
                or src.endswith('.tiff'):
            absolute_urls.add(urljoin(base_url, src))

    return absolute_urls

def save_all_images_as_jpeg(image_url, output_directory):
    # Parse the image URL to get the file extension
    parsed_url = urlparse(image_url)
    file_name_with_extension = os.path.basename(parsed_url.path)
    file_name, file_extension = os.path.splitext(file_name_with_extension)

    # Make the request to the image URL
    response = requests.get(image_url)

    # If the response was successful and the content type is JPEG, save as-is
    if response.status_code == 200 and file_extension.lower() in ['.jpg', '.jpeg']:
        output_path = os.path.join(output_directory, f"{file_name}.JPEG")
        with open(output_path, 'wb') as f:
            f.write(response.content)
    # For other image formats, convert to JPEG
    elif response.status_code == 200:
        # Open the image from the bytes in memory and convert it
        with Image.open(BytesIO(response.content)) as img:
            # Check if the image has an alpha channel
            if img.mode in ('RGBA', 'LA') or ('transparency' in img.info):
                # Create a new image with a white background
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3])  # Use the alpha channel as the mask
                # Define the output path with a .jpg extension
                output_path = os.path.join(output_directory, f"{file_name}.JPEG")
                # Save the new image in JPEG format
                background.save(output_path, 'JPEG', quality=95)
            else:
                # Convert to RGB and save if there's no alpha channel
                rgb_img = img.convert('RGB')
                output_path = os.path.join(output_directory, f"{file_name}.JPEG")
                rgb_img.save(output_path, 'JPEG', quality=95)
    else:
        print(f"Failed to download the image: {image_url}")

if __name__=="__main__":
    url = 'https://www.anandtech.com/show/21084/intel-core-i9-14900k-core-i7-14700k-and-core-i5-14600k-review-raptor-lake-refreshed/9'
    all_urls = get_all_static_images(url)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    images_folder = 'test_images/'
    os.makedirs(os.path.join(script_dir, images_folder), exist_ok=True)
    output_folder = os.path.join(script_dir, images_folder)

    for url in all_urls:
        save_all_images_as_jpeg(url,output_folder)
