from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


OUT_DIR = Path(__file__).resolve().parent
IMG_DIR = OUT_DIR / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)


def font(size, bold=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


FONT_TITLE = font(28, True)
FONT_BOX = font(20, True)
FONT_SMALL = font(16)
FONT_TINY = font(14)


def wrap_text(draw, text, max_width, fnt):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        width = draw.textbbox((0, 0), test, font=fnt)[2]
        if width <= max_width or not current:
            current = test
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_box(draw, xy, title, subtitle="", fill="#F5F8FB", outline="#6B7C93"):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=16, fill=fill, outline=outline, width=3)
    title_lines = wrap_text(draw, title, x2 - x1 - 28, FONT_BOX)
    y = y1 + 18
    for line in title_lines:
        w = draw.textbbox((0, 0), line, font=FONT_BOX)[2]
        draw.text((x1 + (x2 - x1 - w) / 2, y), line, fill="#14213D", font=FONT_BOX)
        y += 25
    if subtitle:
        y += 6
        for line in wrap_text(draw, subtitle, x2 - x1 - 28, FONT_TINY):
            w = draw.textbbox((0, 0), line, font=FONT_TINY)[2]
            draw.text((x1 + (x2 - x1 - w) / 2, y), line, fill="#3D4F63", font=FONT_TINY)
            y += 19


def arrow(draw, start, end, label=None):
    draw.line([start, end], fill="#44546A", width=4)
    sx, sy = start
    ex, ey = end
    if abs(ex - sx) >= abs(ey - sy):
        direction = 1 if ex > sx else -1
        head = [(ex, ey), (ex - 14 * direction, ey - 8), (ex - 14 * direction, ey + 8)]
    else:
        direction = 1 if ey > sy else -1
        head = [(ex, ey), (ex - 8, ey - 14 * direction), (ex + 8, ey - 14 * direction)]
    draw.polygon(head, fill="#44546A")
    if label:
        mx = (sx + ex) / 2
        my = (sy + ey) / 2
        lines = wrap_text(draw, label, 210, FONT_TINY)
        y = my - (len(lines) * 17) / 2
        for line in lines:
            w = draw.textbbox((0, 0), line, font=FONT_TINY)[2]
            draw.rectangle((mx - w / 2 - 5, y - 1, mx + w / 2 + 5, y + 17), fill="#FFFFFF")
            draw.text((mx - w / 2, y), line, fill="#263238", font=FONT_TINY)
            y += 18


def base_canvas(title):
    img = Image.new("RGB", (1600, 1000), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    draw.text((60, 40), title, fill="#0B2545", font=FONT_TITLE)
    draw.line((60, 86, 1540, 86), fill="#D6DEE8", width=3)
    return img, draw


def save(img, name):
    path = IMG_DIR / name
    img.save(path, "PNG")
    return path


def high_level():
    img, d = base_canvas("High-Level Architecture")
    boxes = {
        "user": (70, 410, 290, 540, "User / Client App", "Uploads docs and asks questions"),
        "api": (390, 370, 650, 580, "FastAPI REST API", "Auth, upload, status, Q&A endpoints"),
        "redis": (780, 170, 1030, 300, "Redis", "Message broker for background jobs"),
        "worker": (1160, 170, 1450, 340, "Celery Worker", "Parsing, chunking, embeddings"),
        "s3": (780, 680, 1030, 820, "AWS S3", "Raw document storage"),
        "db": (1160, 600, 1450, 820, "PostgreSQL + pgvector", "Metadata, chunks, vector index"),
        "openai": (1160, 410, 1450, 530, "OpenAI APIs", "Embeddings and answer generation"),
    }
    for key, (x1, y1, x2, y2, title, sub) in boxes.items():
        draw_box(d, (x1, y1, x2, y2), title, sub)
    arrow(d, (290, 475), (390, 475), "HTTP")
    arrow(d, (650, 400), (780, 235), "queue job")
    arrow(d, (1030, 235), (1160, 245), "consume")
    arrow(d, (650, 540), (780, 750), "store file")
    arrow(d, (650, 500), (1160, 690), "metadata / search")
    arrow(d, (1270, 340), (1270, 410), "embeddings")
    arrow(d, (1340, 530), (1340, 600), "answers")
    arrow(d, (1210, 340), (1030, 720), "read raw docs")
    arrow(d, (1390, 340), (1390, 600), "store chunks")
    return save(img, "01_high_level_architecture.png")


def ingestion():
    img, d = base_canvas("Document Ingestion Flow")
    labels = ["User", "API", "S3", "PostgreSQL", "Redis", "Celery Worker", "OpenAI"]
    xs = [100, 320, 540, 760, 980, 1200, 1420]
    for x, label in zip(xs, labels):
        draw_box(d, (x - 80, 130, x + 80, 200), label, "", "#F8FAFC")
        d.line((x, 210, x, 900), fill="#D6DEE8", width=3)
    steps = [
        (0, 1, 270, "Upload document"),
        (1, 2, 340, "Store raw file"),
        (1, 3, 410, "Create document record"),
        (1, 4, 480, "Queue ingestion job"),
        (1, 0, 550, "Return document_id + status"),
        (4, 5, 620, "Worker picks job"),
        (5, 2, 690, "Download document"),
        (5, 6, 760, "Generate embeddings"),
        (5, 3, 830, "Store chunks + vectors, mark ready"),
    ]
    for a, b, y, label in steps:
        arrow(d, (xs[a], y), (xs[b], y), label)
    return save(img, "02_document_ingestion_flow.png")


def qa_flow():
    img, d = base_canvas("Semantic Q&A Flow")
    labels = ["User", "API", "OpenAI", "PostgreSQL + pgvector"]
    xs = [170, 540, 930, 1320]
    for x, label in zip(xs, labels):
        draw_box(d, (x - 130, 150, x + 130, 230), label)
        d.line((x, 245, x, 900), fill="#D6DEE8", width=3)
    steps = [
        (0, 1, 310, "Ask question"),
        (1, 2, 400, "Embed question"),
        (2, 1, 490, "Query vector"),
        (1, 3, 580, "Similarity search"),
        (3, 1, 670, "Top matching chunks"),
        (1, 2, 760, "Question + retrieved context"),
        (2, 1, 850, "Generated answer"),
        (1, 0, 920, "Answer + sources"),
    ]
    for a, b, y, label in steps:
        arrow(d, (xs[a], y), (xs[b], y), label)
    return save(img, "03_semantic_qa_flow.png")


def local_dev():
    img, d = base_canvas("Local Development Setup")
    d.rounded_rectangle((320, 180, 1280, 850), radius=24, outline="#B6C2D1", width=4, fill="#FAFBFC")
    d.text((665, 205), "Docker Compose", fill="#0B2545", font=FONT_BOX)
    draw_box(d, (80, 445, 270, 560), "Developer Machine", "Browser, curl, tests")
    draw_box(d, (420, 320, 680, 455), "FastAPI Container", "REST API")
    draw_box(d, (920, 320, 1180, 455), "Celery Worker", "Background processing")
    draw_box(d, (420, 620, 680, 755), "PostgreSQL + pgvector", "Local vector database")
    draw_box(d, (920, 620, 1180, 755), "Redis", "Local broker")
    arrow(d, (270, 502), (420, 388), "HTTP")
    arrow(d, (680, 388), (920, 688), "enqueue")
    arrow(d, (1180, 688), (1050, 455), "consume")
    arrow(d, (550, 455), (550, 620), "metadata/search")
    arrow(d, (1050, 455), (550, 620), "chunks/vectors")
    return save(img, "04_local_development_setup.png")


def deployment():
    img, d = base_canvas("Deployment View")
    draw_box(d, (80, 180, 330, 320), "GitHub Repository", "Source code")
    draw_box(d, (430, 180, 720, 320), "GitHub Actions", "Build, test, deploy")
    draw_box(d, (820, 180, 1090, 320), "Container Registry", "API + worker images")
    draw_box(d, (1180, 160, 1490, 350), "AWS Runtime", "ECS, EC2, or App Runner")
    draw_box(d, (430, 620, 680, 760), "AWS S3", "Document storage")
    draw_box(d, (760, 620, 1050, 760), "RDS PostgreSQL + pgvector", "Metadata + vectors")
    draw_box(d, (1130, 620, 1380, 760), "Managed Redis", "Queue broker")
    draw_box(d, (620, 415, 900, 540), "OpenAI APIs", "Embeddings + LLM")
    arrow(d, (330, 250), (430, 250), "push")
    arrow(d, (720, 250), (820, 250), "image")
    arrow(d, (1090, 250), (1180, 250), "deploy")
    arrow(d, (1335, 350), (555, 620), "files")
    arrow(d, (1335, 350), (905, 620), "database")
    arrow(d, (1335, 350), (1255, 620), "broker")
    arrow(d, (1180, 300), (900, 475), "AI calls")
    return save(img, "05_deployment_view.png")


def set_style(doc):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10
    for style_name, size, color in [
        ("Heading 1", 16, RGBColor(46, 116, 181)),
        ("Heading 2", 13, RGBColor(46, 116, 181)),
    ]:
        style = styles[style_name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)


def add_diagram(doc, title, path, caption):
    doc.add_heading(title, level=1)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(6.45))
    c = doc.add_paragraph(caption)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.runs[0].italic = True
    c.runs[0].font.color.rgb = RGBColor(85, 85, 85)


def build_doc():
    images = [high_level(), ingestion(), qa_flow(), local_dev(), deployment()]
    doc = Document()
    set_style(doc)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run("Document Intelligence API Architecture")
    run.font.name = "Calibri"
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = RGBColor(11, 37, 69)
    subtitle = doc.add_paragraph("Architecture notes and diagrams for document ingestion, background processing, vector search, and deployment.")
    subtitle.runs[0].font.size = Pt(11)
    subtitle.runs[0].font.color.rgb = RGBColor(85, 85, 85)

    doc.add_heading("Why Redis and Celery Are Used", level=1)
    p = doc.add_paragraph()
    p.add_run("Redis").bold = True
    p.add_run(" acts as the message broker. The API places a small job message into Redis when a large document is uploaded, instead of forcing the user to wait while the document is parsed, chunked, embedded, and saved.")
    p = doc.add_paragraph()
    p.add_run("Celery").bold = True
    p.add_run(" runs the background workers. Those workers pick jobs from Redis and do the slow work: downloading the file, extracting text, splitting it into chunks, calling the embeddings API, and storing chunk vectors in PostgreSQL.")
    doc.add_paragraph("Together, they keep the upload API fast and reliable: the user gets a document_id and status quickly, while heavy processing continues in the background.")
    add_bullet(doc, "Without Redis and Celery, a large upload could block the API request for seconds or minutes.")
    add_bullet(doc, "With Redis and Celery, the API can return quickly and the worker can retry failed processing jobs.")
    add_bullet(doc, "Redis is the queue; Celery is the worker system that executes the queued tasks.")

    captions = [
        "Main components and how requests, storage, background jobs, embeddings, and vector search connect.",
        "What happens after a user uploads a document.",
        "What happens when a user asks a semantic question over stored documents.",
        "How the API, worker, Redis, and PostgreSQL run together during local development.",
        "One reasonable production deployment view using GitHub Actions and AWS services.",
    ]
    titles = [
        "High-Level Architecture",
        "Document Ingestion Flow",
        "Semantic Q&A Flow",
        "Local Development Setup",
        "Deployment View",
    ]
    for idx, (title_text, img, caption) in enumerate(zip(titles, images, captions)):
        doc.add_section(WD_SECTION.NEW_PAGE)
        add_diagram(doc, title_text, img, caption)

    out = OUT_DIR / "Document_Intelligence_API_Architecture.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    print(build_doc())
