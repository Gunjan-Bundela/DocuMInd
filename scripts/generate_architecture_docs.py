from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Flowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
    XPreformatted,
)


OUT_DIR = Path("output/docs")
PDF_PATH = OUT_DIR / "DocuMind_Architecture_Step16.pdf"
DOCX_PATH = OUT_DIR / "DocuMind_Architecture_Step16.docx"


BLUE = colors.HexColor("#1F5F8B")
LIGHT_BLUE = colors.HexColor("#EAF4FB")
GREEN = colors.HexColor("#2E7D62")
LIGHT_GREEN = colors.HexColor("#EAF7F1")
ORANGE = colors.HexColor("#A85D12")
LIGHT_ORANGE = colors.HexColor("#FFF4E6")
GRAY = colors.HexColor("#EEF2F5")
DARK = colors.HexColor("#1F2933")


class BoxDiagram(Flowable):
    def __init__(self, boxes, arrows, width=9.7 * inch, height=5.6 * inch):
        super().__init__()
        self.boxes = boxes
        self.arrows = arrows
        self.width = width
        self.height = height

    def wrap(self, availWidth, availHeight):
        return self.width, self.height

    def draw(self):
        c = self.canv
        max_x = max(x + w for box in self.boxes for x, _y, w, _h in [box["rect"]])
        max_y = max(y + h for box in self.boxes for _x, y, _w, h in [box["rect"]])
        scale = min(self.width / max_x, self.height / max_y, 1)
        c.saveState()
        c.scale(scale, scale)
        c.setLineWidth(1)
        for box in self.boxes:
            x, y, w, h = box["rect"]
            fill = box.get("fill", GRAY)
            stroke = box.get("stroke", colors.HexColor("#9AA6B2"))
            c.setFillColor(fill)
            c.setStrokeColor(stroke)
            c.roundRect(x, y, w, h, 8, stroke=1, fill=1)
            c.setFillColor(DARK)
            c.setFont("Helvetica-Bold", box.get("font_size", 8.5))
            lines = box["text"].split("\n")
            line_y = y + h - 13
            for line in lines:
                if line.startswith("  "):
                    c.setFont("Helvetica", box.get("font_size", 8))
                    line = line.strip()
                else:
                    c.setFont("Helvetica-Bold", box.get("font_size", 8.5))
                c.drawCentredString(x + w / 2, line_y, line)
                line_y -= 11

        c.setStrokeColor(colors.HexColor("#4B5563"))
        c.setFillColor(colors.HexColor("#4B5563"))
        c.setLineWidth(1.2)
        for arrow in self.arrows:
            x1, y1, x2, y2 = arrow
            c.line(x1, y1, x2, y2)
            self._arrow_head(c, x1, y1, x2, y2)
        c.restoreState()

    @staticmethod
    def _arrow_head(c, x1, y1, x2, y2):
        import math

        angle = math.atan2(y2 - y1, x2 - x1)
        length = 7
        spread = 0.45
        p1 = (
            x2 - length * math.cos(angle - spread),
            y2 - length * math.sin(angle - spread),
        )
        p2 = (
            x2 - length * math.cos(angle + spread),
            y2 - length * math.sin(angle + spread),
        )
        c.line(x2, y2, p1[0], p1[1])
        c.line(x2, y2, p2[0], p2[1])


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "Title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=28,
            textColor=BLUE,
            alignment=TA_CENTER,
            spaceAfter=16,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=BLUE,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=DARK,
            spaceBefore=8,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=DARK,
            spaceAfter=5,
        ),
        "small": ParagraphStyle(
            "Small",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8,
            leading=10,
            textColor=DARK,
        ),
        "center": ParagraphStyle(
            "Center",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=10,
            leading=13,
            alignment=TA_CENTER,
            textColor=DARK,
        ),
    }


def add_header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#6B7280"))
    canvas.drawString(0.55 * inch, 0.35 * inch, "DocuMind API Architecture - through Step 16")
    canvas.drawRightString(10.45 * inch, 0.35 * inch, f"Page {doc.page}")
    canvas.restoreState()


def table(data, col_widths):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), BLUE),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("LEADING", (0, 0), (-1, -1), 10),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D0D9")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return t


def code_block(text, style_map):
    return XPreformatted(
        text,
        ParagraphStyle(
            "CodeBlock",
            parent=style_map["small"],
            fontName="Courier",
            fontSize=5.4,
            leading=6.4,
            leftIndent=4,
            rightIndent=4,
            borderColor=colors.HexColor("#C7D0D9"),
            borderWidth=0.4,
            borderPadding=5,
            backColor=colors.HexColor("#F8FAFC"),
        ),
    )


def build_pdf():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=landscape(letter),
        rightMargin=0.55 * inch,
        leftMargin=0.55 * inch,
        topMargin=0.45 * inch,
        bottomMargin=0.55 * inch,
    )
    s = styles()
    story = []

    story.append(Paragraph("DocuMind API Architecture", s["title"]))
    story.append(Paragraph("Print reference covering the code completed through Step 16: S3 storage, document processing, embeddings, vector search, question answering, tests, and Podman services.", s["center"]))
    story.append(Spacer(1, 12))
    story.append(
        table(
            [
                ["Layer", "What exists now", "Main files"],
                ["API", "FastAPI routes for upload, status, vector search, and ask", "app/main.py, app/api/routes/documents.py"],
                ["Storage", "Local or S3 upload/read based on STORAGE_BACKEND and s3:// paths", "app/services/storage.py"],
                ["Background work", "Celery task processes uploaded PDFs through Redis", "app/celery_app.py, app/tasks/document_tasks.py"],
                ["RAG", "PDF extraction, chunking, embeddings, pgvector search, LLM answer", "app/services/*.py, app/models/document.py"],
                ["Runtime", "Podman compose for API, worker, PostgreSQL pgvector, Redis", "compose.yml, Containerfile"],
            ],
            [1.35 * inch, 4.4 * inch, 3.0 * inch],
        )
    )
    story.append(Spacer(1, 10))
    story.append(Paragraph("Key Endpoints", s["h1"]))
    story.append(
        table(
            [
                ["Endpoint", "Purpose", "Main behavior"],
                ["GET /", "Root check", "Returns API running message and environment."],
                ["GET /health", "Health check", "Calls database connection check and returns database true/false."],
                ["POST /documents/upload", "Upload PDF", "Validates PDF, stores file locally or S3, writes document row, sends Celery job."],
                ["GET /documents/{document_id}/status", "Processing status", "Returns uploaded, processing, ready, or failed."],
                ["POST /documents/{document_id}/search", "Vector search", "Embeds question and returns top chunks by cosine distance."],
                ["POST /documents/{document_id}/ask", "RAG answer", "Retrieves chunks, sends context to chat model, returns answer and sources."],
            ],
            [2.25 * inch, 2.1 * inch, 4.4 * inch],
        )
    )

    story.append(PageBreak())
    story.append(Paragraph("Upload Flow", s["h1"]))
    story.append(BoxDiagram(*upload_diagram()))
    story.append(Paragraph("The upload route creates the document id before saving so the same id can be used in the S3 object key or local filename. The database stores only metadata and storage_path, not the PDF bytes.", s["body"]))

    story.append(PageBreak())
    story.append(Paragraph("Celery Processing Flow", s["h1"]))
    story.append(BoxDiagram(*processing_diagram()))
    story.append(Paragraph("open_stored_file normalizes storage: local paths pass through unchanged, while s3:// paths are downloaded to a temporary PDF before pypdf extraction.", s["body"]))

    story.append(PageBreak())
    story.append(Paragraph("Search And Ask Flow", s["h1"]))
    story.append(BoxDiagram(*qa_diagram()))
    story.append(Paragraph("LangChain is used only for chunking. Vector search is PostgreSQL pgvector cosine distance through SQLAlchemy. OpenAI is used for embeddings and final chat answers.", s["body"]))

    story.append(PageBreak())
    story.append(Paragraph("Data Model", s["h1"]))
    story.append(
        table(
            [
                ["Table", "Field", "Meaning"],
                ["documents", "id", "UUID primary key generated at upload time."],
                ["documents", "original_filename, content_type, file_size", "File metadata. file_size is currently nullable."],
                ["documents", "storage_path", "Local path or s3://bucket/key for the uploaded PDF."],
                ["documents", "status", "document_status enum: uploaded, processing, ready, failed."],
                ["documents", "error_message", "Worker exception text when processing fails."],
                ["document_chunks", "document_id", "Foreign key to documents with cascade delete."],
                ["document_chunks", "chunk_index", "Chunk order within one document."],
                ["document_chunks", "content", "Plain text chunk extracted from PDF."],
                ["document_chunks", "embedding", "pgvector Vector(1536) used for similarity search."],
            ],
            [1.6 * inch, 2.5 * inch, 4.65 * inch],
        )
    )
    story.append(Spacer(1, 8))
    story.append(Paragraph("Configuration Matrix", s["h1"]))
    story.append(
        table(
            [
                ["Setting", "Local terminal value", "Container compose value / note"],
                ["DATABASE_URL", "localhost:15432", "postgres:5432 inside containers"],
                ["REDIS_URL / CELERY_*", "localhost:6379", "redis:6379 inside containers"],
                ["STORAGE_BACKEND", "local or s3", "s3 for AWS-backed file storage"],
                ["S3_BUCKET_NAME / AWS_REGION", "Required when STORAGE_BACKEND=s3", "Keep bucket private"],
                ["OPENAI_API_KEY", "Required for embeddings and ask", "Never commit real key"],
                ["EMBEDDING_MODEL", "text-embedding-3-small", "Vector column is 1536 dimensions"],
                ["CHAT_MODEL", "gpt-4.1-mini", "Used by answer_question_from_chunks"],
            ],
            [2.4 * inch, 3.0 * inch, 3.35 * inch],
        )
    )

    story.append(PageBreak())
    story.append(Paragraph("Runtime Services", s["h1"]))
    story.append(BoxDiagram(*runtime_diagram(), height=4.6 * inch))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Operational Checklist", s["h1"]))
    story.append(
        table(
            [
                ["Check", "Command / Expected result"],
                ["Start core services", "podman machine start; podman compose up -d"],
                ["Local health", "curl http://127.0.0.1:8000/health -> database true"],
                ["Upload", "POST /documents/upload returns document_id and uploaded"],
                ["Processing", "GET /documents/{id}/status eventually returns ready"],
                ["S3 validation", "Object exists under uploads/{document_id}/{filename}"],
                ["RAG validation", "POST /documents/{id}/ask returns answer and source_chunks"],
            ],
            [2.2 * inch, 6.55 * inch],
        )
    )
    story.append(PageBreak())
    story.append(Paragraph("Appendix A: Full Mermaid Source", s["h1"]))
    story.append(Paragraph("Main system flowchart", s["h2"]))
    story.append(code_block(MAIN_MERMAID, s))
    story.append(PageBreak())
    story.append(Paragraph("Appendix A: Full Mermaid Source continued", s["h1"]))
    story.append(Paragraph("Database ER diagram", s["h2"]))
    story.append(code_block(ER_MERMAID, s))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Runtime services diagram", s["h2"]))
    story.append(code_block(RUNTIME_MERMAID, s))

    doc.build(story, onFirstPage=add_header_footer, onLaterPages=add_header_footer)


def upload_diagram():
    boxes = [
        b("User uploads PDF", 10, 250, LIGHT_BLUE),
        b("FastAPI\nPOST /documents/upload", 150, 250, LIGHT_BLUE),
        b("Validate content_type\napplication/pdf", 310, 250, LIGHT_ORANGE),
        b("Generate UUID\nfor document_id", 490, 250, LIGHT_ORANGE),
        b("save_upload_file", 660, 250, LIGHT_GREEN),
        b("S3 backend\nput_object\ns3://bucket/key", 650, 135, LIGHT_GREEN),
        b("Local backend\nwrite storage/uploads", 650, 20, GRAY),
        b("documents row\nstatus=uploaded\nstorage_path saved", 390, 95, LIGHT_BLUE),
        b("Redis job\nprocess_document.delay", 150, 95, LIGHT_ORANGE),
        b("Response\ndocument_id/status/filename", 10, 95, LIGHT_BLUE),
    ]
    arrows = [
        arr(120, 280, 150, 280),
        arr(275, 280, 310, 280),
        arr(455, 280, 490, 280),
        arr(615, 280, 660, 280),
        arr(720, 250, 720, 205),
        arr(720, 250, 720, 90),
        arr(650, 160, 530, 145),
        arr(650, 45, 530, 115),
        arr(390, 125, 275, 125),
        arr(150, 125, 120, 125),
    ]
    return boxes, arrows


def processing_diagram():
    boxes = [
        b("Redis task\nprocess_document", 10, 260, LIGHT_ORANGE),
        b("Celery worker\nloads Document", 160, 260, LIGHT_BLUE),
        b("status=processing\ncommit", 330, 260, LIGHT_BLUE),
        b("open_stored_file", 500, 260, LIGHT_GREEN),
        b("If s3://\ndownload temp PDF", 660, 315, LIGHT_GREEN),
        b("If local\nuse path directly", 660, 205, GRAY),
        b("extract_text_from_pdf\npypdf PdfReader", 500, 105, LIGHT_BLUE),
        b("chunk_text\nRecursiveCharacterTextSplitter", 330, 105, LIGHT_BLUE),
        b("generate_embeddings\nOpenAI embeddings", 160, 105, LIGHT_GREEN),
        b("Save DocumentChunk\ncontent + embedding", 10, 105, LIGHT_BLUE),
        b("status=ready\nor failed + error", 10, 10, LIGHT_ORANGE),
    ]
    arrows = [
        arr(125, 290, 160, 290),
        arr(285, 290, 330, 290),
        arr(455, 290, 500, 290),
        arr(625, 290, 660, 345),
        arr(625, 290, 660, 235),
        arr(660, 315, 590, 170),
        arr(660, 205, 590, 155),
        arr(500, 135, 455, 135),
        arr(330, 135, 285, 135),
        arr(160, 135, 125, 135),
        arr(65, 105, 65, 75),
    ]
    return boxes, arrows


def qa_diagram():
    boxes = [
        b("User question", 10, 260, LIGHT_BLUE),
        b("POST /search\nor POST /ask", 150, 260, LIGHT_BLUE),
        b("generate_embedding\nquestion vector", 310, 260, LIGHT_GREEN),
        b("pgvector cosine search\nfilter document_id\nlimit top K", 500, 260, LIGHT_GREEN),
        b("Top matching chunks", 690, 260, LIGHT_BLUE),
        b("/search response\nchunks only", 690, 105, GRAY),
        b("/ask\nbuild context", 500, 105, LIGHT_ORANGE),
        b("OpenAI chat model\ngpt-4.1-mini", 310, 105, LIGHT_GREEN),
        b("Answer + source_chunks", 150, 105, LIGHT_BLUE),
    ]
    arrows = [
        arr(120, 290, 150, 290),
        arr(275, 290, 310, 290),
        arr(455, 290, 500, 290),
        arr(650, 290, 690, 290),
        arr(745, 260, 745, 175),
        arr(690, 275, 600, 175),
        arr(500, 135, 455, 135),
        arr(310, 135, 275, 135),
    ]
    return boxes, arrows


def runtime_diagram():
    boxes = [
        b("podman compose", 20, 205, LIGHT_ORANGE),
        b("documind_api\nFastAPI / Uvicorn", 190, 305, LIGHT_BLUE),
        b("documind_worker\nCelery", 190, 105, LIGHT_BLUE),
        b("documind_postgres\nPostgreSQL + pgvector", 420, 305, LIGHT_GREEN),
        b("documind_redis\nRedis broker/result", 420, 105, LIGHT_GREEN),
        b("AWS S3 bucket\nraw PDFs", 650, 305, LIGHT_ORANGE),
        b("OpenAI API\nembeddings + chat", 650, 105, LIGHT_ORANGE),
    ]
    arrows = [
        arr(145, 235, 190, 335),
        arr(145, 235, 190, 135),
        arr(315, 335, 420, 335),
        arr(315, 135, 420, 135),
        arr(315, 310, 420, 160),
        arr(315, 160, 420, 310),
        arr(545, 335, 650, 335),
        arr(545, 135, 650, 135),
        arr(545, 310, 650, 160),
    ]
    return boxes, arrows


def b(text, x, y, fill):
    return {"text": text, "rect": (x, y, 125, 58), "fill": fill}


def arr(x1, y1, x2, y2):
    return (x1, y1, x2, y2)


def build_docx():
    doc = Document()
    section = doc.sections[0]
    section.orientation = 1
    section.page_width = Inches(11)
    section.page_height = Inches(8.5)
    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.55)
    section.left_margin = Inches(0.6)
    section.right_margin = Inches(0.6)

    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(9)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("DocuMind API Architecture - Step 16")
    run.bold = True
    run.font.size = Pt(22)
    run.font.color.rgb = RGBColor(31, 95, 139)

    subtitle = doc.add_paragraph(
        "Print reference for upload, S3/local storage, Celery processing, embeddings, pgvector search, question answering, and Podman runtime."
    )
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_docx_heading(doc, "1. System Overview")
    add_docx_table(
        doc,
        ["Layer", "What exists now", "Main files"],
        [
            ["API", "FastAPI routes for upload, status, search, and ask.", "app/main.py; app/api/routes/documents.py"],
            ["Storage", "Local or S3 upload/read based on STORAGE_BACKEND and s3:// paths.", "app/services/storage.py"],
            ["Worker", "Celery task processes uploaded PDFs via Redis.", "app/celery_app.py; app/tasks/document_tasks.py"],
            ["RAG", "Extraction, chunking, embeddings, pgvector search, LLM answers.", "app/services/*.py; app/models/document.py"],
            ["Runtime", "Podman compose for API, worker, PostgreSQL pgvector, Redis.", "compose.yml; Containerfile"],
        ],
    )

    add_docx_heading(doc, "2. Upload Flow")
    add_docx_steps(
        doc,
        [
            "POST /documents/upload receives a PDF and rejects non-PDF content types.",
            "The route generates document_id before saving the file.",
            "save_upload_file checks STORAGE_BACKEND.",
            "For s3, boto3 put_object writes uploads/{document_id}/{filename} and returns s3://bucket/key.",
            "For local, the file is written under storage/uploads and the local path is returned.",
            "A documents row stores metadata, status=uploaded, and storage_path.",
            "process_document.delay(document.id) sends the job to Redis.",
        ],
    )

    add_docx_heading(doc, "3. Celery Processing Flow")
    add_docx_steps(
        doc,
        [
            "Worker loads the document by id and marks status=processing.",
            "open_stored_file returns a local readable PDF path.",
            "If storage_path starts with s3://, the worker downloads the object to a temporary PDF.",
            "extract_text_from_pdf uses pypdf PdfReader and fails if no readable text exists.",
            "chunk_text uses RecursiveCharacterTextSplitter and returns list[str].",
            "generate_embeddings calls OpenAI embeddings API for all chunks.",
            "Each DocumentChunk row stores document_id, chunk_index, content, embedding, and token_count=None.",
            "The document becomes ready, or failed with error_message on exception.",
        ],
    )

    add_docx_heading(doc, "4. Search And Ask Flow")
    add_docx_steps(
        doc,
        [
            "SearchRequest and AskRequest accept question and limit.",
            "generate_embedding creates a vector for the question.",
            "search_similar_chunks filters by document_id and orders by embedding.cosine_distance(question_embedding).",
            "POST /documents/{id}/search returns chunk_index and content.",
            "POST /documents/{id}/ask builds context from top chunks.",
            "answer_question_from_chunks sends context and question to the chat model with temperature=0.",
            "The response includes answer and source_chunks.",
        ],
    )

    add_docx_heading(doc, "5. Data Model")
    add_docx_table(
        doc,
        ["Table", "Important fields"],
        [
            ["documents", "id, original_filename, content_type, file_size, storage_path, status, error_message, created_at, updated_at, processed_at"],
            ["document_chunks", "id, document_id, chunk_index, content, page_number, token_count, embedding Vector(1536), created_at"],
        ],
    )

    add_docx_heading(doc, "6. Runtime And Configuration")
    add_docx_table(
        doc,
        ["Setting / service", "Meaning"],
        [
            ["DATABASE_URL", "Use localhost:15432 from Mac terminal; postgres:5432 inside compose containers."],
            ["REDIS_URL and CELERY_*", "Use localhost:6379 from Mac terminal; redis:6379 inside compose containers."],
            ["STORAGE_BACKEND", "local for local files or s3 for AWS S3."],
            ["S3_BUCKET_NAME / AWS_REGION", "Required when STORAGE_BACKEND=s3."],
            ["OPENAI_API_KEY", "Required for embeddings and ask; never commit real key."],
            ["compose.yml", "Defines documind_api, documind_worker, documind_postgres, documind_redis."],
        ],
    )

    doc.save(DOCX_PATH)


def add_docx_heading(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(31, 95, 139)


def add_docx_steps(doc, steps):
    for item in steps:
        p = doc.add_paragraph(style=None)
        p.style = doc.styles["List Number"]
        p.add_run(item)


def add_docx_table(doc, headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for idx, header in enumerate(headers):
        cell = t.rows[0].cells[idx]
        cell.text = header
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.bold = True
    for row in rows:
        cells = t.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = value
    doc.add_paragraph("")


if __name__ == "__main__":
    build_pdf()
    build_docx()
    print(PDF_PATH)
    print(DOCX_PATH)
