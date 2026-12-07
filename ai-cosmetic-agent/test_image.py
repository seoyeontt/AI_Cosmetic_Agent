
import os
import base64
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

result = client.images.generate(
    model="gpt-image-2.6-flare",
    prompt="Luxury premium peptide repair serum bottle, elegant white and silver glass packaging, minimal Korean skincare branding, professional cosmetic product photography, clean studio background, realistic 3D product mockup",
    size="1024x1024",
    quality="low",
    n=1
)

image_data = base64.b64decode(result.data[0].b64_json)
with open("package_test.png", "wb") as f:
    f.write(image_data)

print("이미지 생성 완료")
