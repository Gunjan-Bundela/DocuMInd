# DocuMind API Project Checklist

## 1. Clean The Foundation

- [x] Rename `requirement.txt` to `requirements.txt`
- [x] Rename `Readme.md` to `README.md`
- [x] Fix `docker-compose.yml` filename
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

- [ ] Add PostgreSQL service in Docker Compose
- [ ] Enable `pgvector`
- [ ] Confirm database starts locally
- [ ] Confirm API can connect to database
- [ ] Make `/health` return database as `true`

## 4. Add Database Models

- [ ] Create `Document` model
- [ ] Create `DocumentChunk` model
- [ ] Add document status field
- [ ] Add file metadata fields
- [ ] Add chunk content fields
- [ ] Add embedding/vector field later

## 5. Add Migrations

- [ ] Add Alembic
- [ ] Configure Alembic database URL
- [ ] Create first migration
- [ ] Run migration
- [ ] Verify tables exist

## 6. Create Document Upload API

- [ ] Add `POST /documents/upload`
- [ ] Accept PDF upload
- [ ] Save file locally first
- [ ] Create document record in database
- [ ] Return `document_id` and `status`

## 7. Create Document Status API

- [ ] Add `GET /documents/{document_id}/status`
- [ ] Return document processing status
- [ ] Handle missing document ID

## 8. Add Text Extraction

- [ ] Extract text from PDF
- [ ] Handle empty or unreadable PDFs
- [ ] Connect extraction to document processing flow

## 9. Add Chunking

- [ ] Choose chunking strategy
- [ ] Split extracted text into chunks
- [ ] Store chunks in database
- [ ] Include `document_id`
- [ ] Include `chunk_index`
- [ ] Include chunk content

## 10. Add Redis And Celery

- [ ] Add Redis service in Docker Compose
- [ ] Add Celery configuration
- [ ] Create Celery worker
- [ ] Move document processing into background task
- [ ] Return upload response without waiting for processing

## 11. Add Embeddings

- [ ] Add OpenAI API key to `.env.example`
- [ ] Add OpenAI API key to local `.env`
- [ ] Generate embeddings for chunks
- [ ] Store embeddings in PostgreSQL using pgvector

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

## 15. Add Full Docker Compose Stack

- [ ] Add API service
- [ ] Add PostgreSQL + pgvector service
- [ ] Add Redis service
- [ ] Add Celery worker service
- [ ] Confirm full stack runs locally

## 16. Add S3 Storage

- [ ] Add S3 config
- [ ] Upload raw documents to S3
- [ ] Keep local storage option for development
- [ ] Store S3 path in document record

## 17. Add CI/CD

- [ ] Add GitHub Actions workflow
- [ ] Run tests in CI
- [ ] Build Docker image
- [ ] Prepare deployment step

## 18. Add Production Deployment

- [ ] Choose AWS runtime
- [ ] Configure RDS PostgreSQL with pgvector
- [ ] Configure S3 bucket
- [ ] Configure Redis or ElastiCache
- [ ] Configure secrets
- [ ] Deploy API and worker
