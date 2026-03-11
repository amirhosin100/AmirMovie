import io
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile

def create_image(name="test.png"):
    image = Image.new('RGB', (100, 100), color='white')
    image_byte = io.BytesIO()
    image.save(image_byte, format='PNG')
    image_byte.seek(0)

    return SimpleUploadedFile(name, image_byte.read(), content_type="image/jpeg")