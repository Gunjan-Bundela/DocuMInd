# DocuMind API Project Checklist

## 1. Clean The Foundation

- [x] Rename `requirement.txt` to `requirements.txt`
- [x] Rename `Readme.md` to `README.md`
- [x] Use Podman-compatible `compose.yml` filename
- [x] Choose async database access

## 2. Create Local Environment

- [ ] Create virtual environment
- [ ] Activate virtual environment
- [ ] Install dependencies
- [ ] Create `.env` from `.env.example`
- [ ] Start FastAPI locally
- [ ] Check `/`
- [ ] Check `/health`
- [ ] Check `/docs`

## 3. Set Up PostgreSQL

- [x] Set up PostgreSQL locally, remotely, or with Podman
- [x] Enable `pgvector`
- [x] Confirm database starts locally
- [x] Confirm API can connect to database
- [x] Make `/health` return database as `true`

## 4. Add Database Models

- [x] Create `Document` model
- [x] Create `DocumentChunk` model
- [x] Add document status field
- [x] Add file metadata fields
- [x] Add chunk content fields
- [x] Add embedding/vector field later

## 5. Add Migrations

- [x] Add Alembic
- [x] Configure Alembic database URL
- [x] Create first migration
- [x] Run migration
- [x] Verify tables exist

## 6. Create Document Upload API

- [x] Add `POST /documents/upload`
- [x] Accept PDF upload
- [x] Save file locally first
- [x] Create document record in database
- [x] Return `document_id` and `status`

## 7. Create Document Status API

- [x] Add `GET /documents/{document_id}/status`
- [x] Return document processing status
- [x] Handle missing document ID

## 8. Add Text Extraction

- [x] Extract text from PDF
- [x] Handle empty or unreadable PDFs
- [x] Connect extraction to document processing flow

## 9. Add Chunking

- [x] Choose chunking strategy
- [x] Split extracted text into chunks

## 10. Add Redis And Celery

- [x] Configure Redis URL for local, remote, or Podman Redis
- [x] Add Celery configuration
- [x] Create Celery worker
- [x] Move document processing into background task
- [x] Return upload response without waiting for processing

## 10.5 Save Chunks To Database

- [x] Store chunks in `document_chunks`
- [x] Include `document_id`
- [x] Include `chunk_index`
- [x] Include chunk content
- [x] Mark document `ready` after chunks are saved

## 11. Add Embeddings

- [x] Add OpenAI API key to `.env.example`
- [x] Add OpenAI API key to local `.env`
- [x] Generate embeddings for chunks
- [x] Store embeddings in PostgreSQL using pgvector

## 12. Add Vector Search

- [ ] Generate embedding for user question
- [ ] Search matching chunks in pgvector
- [ ] Filter search by `document_id`
- [ ] Return top relevant chunks

## 13. Add Question Answering API

- [ ] Add `POST /documents/{document_id}/ask`
- [ ] Accept user question
- [ ] Retrieve relevant chunks
- [ ] Send context and question to LLM
- [ ] Return answer
- [ ] Return source chunks

## 14. Add Tests

- [ ] Add health endpoint test
- [ ] Add upload endpoint test
- [ ] Add chunking test
- [ ] Add text extraction test
- [ ] Add vector search test later

## 15. Add Full Podman Compose Stack

- [ ] Add API service
- [ ] Add PostgreSQL + pgvector service
- [ ] Add Redis service
- [ ] Add Celery worker service
- [ ] Confirm full stack runs locally with Podman

## 16. Add S3 Storage

- [ ] Add S3 config
- [ ] Upload raw documents to S3
- [ ] Keep local storage option for development
- [ ] Store S3 path in document record

## 17. Add CI/CD

- [ ] Add GitHub Actions workflow
- [ ] Run tests in CI
- [ ] Build container image
- [ ] Prepare deployment step

## 18. Add Production Deployment

- [ ] Choose AWS runtime
- [ ] Configure RDS PostgreSQL with pgvector
- [ ] Configure S3 bucket
- [ ] Configure Redis or ElastiCache
- [ ] Configure secrets
- [ ] Deploy API and worker
