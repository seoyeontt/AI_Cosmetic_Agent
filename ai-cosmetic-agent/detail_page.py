
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

WIDTH = 900
BG = "#F7F5F0"
DARK = "#26372C"
GREEN = "#254A35"
GRAY = "#77776F"
GOLD = "#B39A70"
WHITE = "#FFFFFF"

def create_detail_page(product_name, ingredient, concept, plan, design, detail_page, image_data):
    font_path = "C:/Windows/Fonts/malgun.ttf"
    bold_path = "C:/Windows/Fonts/malgunbd.ttf"

    font = ImageFont.truetype(font_path, 25)
    small = ImageFont.truetype(font_path, 19)
    heading = ImageFont.truetype(bold_path, 34)
    title = ImageFont.truetype(bold_path, 48)

    product_image = Image.open(BytesIO(image_data)).convert("RGB")
    product_image.thumbnail((650, 650), Image.Resampling.LANCZOS)

    page = Image.new("RGB", (WIDTH, 6000), BG)
    draw = ImageDraw.Draw(page)
    y = 65

    def center_text(text, selected_font, color=DARK, gap=18):
        nonlocal y
        text = str(text)
        lines = []
        line = ""

        for char in text:
            if draw.textlength(line + char, font=selected_font) > WIDTH - 120:
                lines.append(line)
                line = char
            else:
                line += char

        if line:
            lines.append(line)

        for line in lines:
            text_width = draw.textlength(line, font=selected_font)
            draw.text(((WIDTH - text_width) / 2, y), line, font=selected_font, fill=color)
            y += selected_font.size + gap

    def section_title(english, korean):
        nonlocal y
        y += 35
        center_text(english, small, GOLD)
        center_text(korean, heading, GREEN, 20)
        y += 20

    def paragraph(text):
        nonlocal y
        center_text(text, font, GRAY, 18)
        y += 15

    def line():
        nonlocal y
        draw.line((100, y, WIDTH - 100, y), fill="#DDD8CE", width=2)
        y += 35

    # 01. 메인 비주얼
    center_text("AI COSMETIC LAB", small, GOLD)
    y += 25
    center_text(product_name, title, GREEN)
    center_text("DAILY ANTI-AGING CARE", small, GRAY)
    y += 20

    image_x = (WIDTH - product_image.width) // 2
    page.paste(product_image, (image_x, y))
    y += product_image.height + 35

    center_text("매일의 피부 루틴에 더하는 작은 변화", heading, GREEN)
    paragraph("히알루론산 보습 기반에 펩타이드 리페어 컨셉을 더한 데일리 세럼")
    line()

    # 02. 제품 핵심 특징
    section_title("PRODUCT POINT", "매일을 위한 세 가지 포인트")

    features = [
        ("01", "HYDRATION", "히알루론산 기반의 데일리 보습 컨셉"),
        ("02", "PEPTIDE", "펩타이드 리페어 컨셉을 담은 스킨케어"),
        ("03", "DAILY ROUTINE", "매일의 루틴에 자연스럽게 더하는 세럼")
    ]

    for number, english, korean in features:
        center_text(number, small, GOLD)
        center_text(english, heading, GREEN)
        paragraph(korean)
        y += 15

    line()

    # 03. 성분 컨셉
    section_title("KEY INGREDIENT", "성분에 담은 제품 컨셉")
    center_text("HYALURONIC ACID", heading, GREEN)
    paragraph("히알루론산을 중심으로 촉촉한 사용감을 지향합니다.")
    y += 20
    center_text("PEPTIDE", heading, GREEN)
    paragraph("펩타이드 리페어 컨셉을 담은 데일리 스킨케어 세럼입니다.")
    line()

    # 04. 패키지 디자인
    section_title("PACKAGE DESIGN", "차분하게 완성한 그린 프리미엄")
    center_text("DEEP GREEN · WARM IVORY · BRASS", small, GOLD)
    paragraph("절제된 컬러와 미니멀한 디자인으로 화장대 위에 자연스럽게 어울리는 패키지를 제안합니다.")
    y += 20

    page.paste(product_image, (image_x, y))
    y += product_image.height + 35
    line()

    # 05. 사용 방법
    section_title("HOW TO USE", "간편하게 더하는 데일리 루틴")

    steps = [
        ("01", "세안 후 토너를 사용합니다."),
        ("02", "세럼을 적당량 덜어냅니다."),
        ("03", "얼굴에 부드럽게 펴 발라줍니다."),
        ("04", "필요에 따라 보습제로 마무리합니다.")
    ]

    for number, description in steps:
        center_text(number, small, GOLD)
        center_text(description, font, DARK)
        y += 10

    line()

    # 06. 마무리
    y += 20
    center_text("YOUR DAILY GREEN RITUAL", small, GOLD)
    center_text("오늘의 루틴에, 한 단계만 더하세요", heading, GREEN)
    paragraph("펩타이드 리페어 세럼")
    y += 30
    center_text("AI-GENERATED COSMETIC CONCEPT", small, GRAY)

    y += 70
    final_page = page.crop((0, 0, WIDTH, y))

    output = BytesIO()
    final_page.save(output, format="PNG")
    return output.getvalue()
