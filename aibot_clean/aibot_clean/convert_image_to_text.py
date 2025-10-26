from google.cloud import vision
from google.oauth2 import service_account
import re
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

ocr_error_corrections = {
    r'19-': 'i9-',
    r'l9-': 'i9-',
    r'l7-': 'i7-',
    r'17-': 'i7-',
    r'15-': 'i5-',
    r'l5': 'i5-',
    r'Corc': 'Core',
    r'Intcl': 'Intel',
    r'Ryzcn': 'Ryzen'
}

def ocr_correction_function(match):
    return ocr_error_corrections[match.group(0)]

def is_url(input_string):
    # Regular expression for detecting a URL
    url_pattern = re.compile(
        r'^(?:http|ftp|https)://'  # Scheme
        r'(?:[\w_-]+(?:(?:\.[\w_-]+)+))'  # Domain
        r'(?:[\w.,@?^=%&:/~+#-]*[\w@?^=%&/~+#-])?$'  # Path and query
    )
    if re.match(url_pattern, input_string):
        return True
    return False

def format_annotations_for_underlying_barplot(annotations):
    lines = {}
    formatted_lines = []
    pattern = re.compile('|'.join(re.escape(key) for key in ocr_error_corrections.keys()))

    for annotation in annotations[1:]:  # Skip the first element, which contains all detected text
        vertices = annotation.bounding_poly.vertices
        y_coordinate = sum(vertex.y for vertex in vertices) / 4  # Average Y-coordinate of the bounding box

        # Allow for some variance in Y-coordinate to group text on the same line
        line_key = round(y_coordinate / 10)  # Adjust the divisor to control the grouping tolerance

        if line_key not in lines:
            lines[line_key] = []

        lines[line_key].append(
            (sum(vertex.x for vertex in vertices) / 4, annotation.description))  # Average X-coordinate and text

    for line_key in sorted(lines.keys()):
        line_content = [text for _, text in sorted(lines[line_key])]
        line_content = [pattern.sub(ocr_correction_function, elt) for elt in line_content]
        #print(line_content)
        formatted_lines.append(' '.join(line_content))

    return formatted_lines

def image_to_text(img_resource, cloud_credentials_json=None):
    # If no credentials file provided, use the one from environment variable
    if cloud_credentials_json is None:
        cloud_credentials_json = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
        if not cloud_credentials_json:
            raise ValueError("GOOGLE_APPLICATION_CREDENTIALS environment variable is not set")
    credentials = service_account.Credentials.from_service_account_file(cloud_credentials_json)
    # Initialize the Vision client
    client = vision.ImageAnnotatorClient(credentials=credentials)

    # Set up ImageContext with language hints
    image_context = vision.ImageContext(language_hints=["en"])

    if is_url(img_resource):
        image = vision.Image()
        image.source.image_uri = img_resource
    else:
        with open(img_resource, 'rb') as image_file:
            content = image_file.read()
        image = vision.Image(content=content)

    response = client.text_detection(image=image,image_context=image_context)
    annotations = response.text_annotations
    #print(f"length of annotations:{len(annotations)}")
    if len(annotations) > 0:
        return format_annotations_for_underlying_barplot(annotations)
    else:
        return None

if __name__=="__main__":
    cloud_credentials_json = '/Users/gkartik/aibot-413801-a9f5d559eb28.json'
    #img_resource = 'https://images.anandtech.com/graphs/graph21084/133970.png'
    #img_resource = '/Users/gkartik/Downloads/aibot/test_video_frames2/frame_at_600.00_seconds.png'
    img_resource = '/Users/gkartik/Downloads/aibot/test_images/133997.JPEG'
    formatted_list = image_to_text(img_resource, cloud_credentials_json)
    #print(formatted_list)