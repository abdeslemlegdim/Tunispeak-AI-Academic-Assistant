# API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication
Currently no authentication required. For production, implement API keys or OAuth.

## Endpoints

### Health Check

#### GET `/health`
Check system status and readiness.

**Response:**
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "indexed": true,
  "supported_languages": ["fr", "ar", "tn"]
}
```

**Status Codes:**
- `200`: System is healthy

---

### Ask Question

#### POST `/ask`
Submit a question and receive an answer with source attribution.

**Request Body:**
```json
{
  "question": "Comment puis-je m'inscrire à un cours?",
  "language": "fr",
  "top_k": 3
}
```

**Parameters:**
- `question` (string, required): The question to ask
- `language` (string, optional): Language code (fr/ar/tn). Auto-detected if not provided.
- `top_k` (integer, optional): Number of source documents to return. Default: 3

**Response:**
```json
{
  "question": "Comment puis-je m'inscrire à un cours?",
  "answer": "Pour vous inscrire à un cours, vous devez...",
  "sources": [
    {
      "id": 1,
      "filename": "reglement_inscription.pdf",
      "source": "/data/documents/reglement_inscription.pdf",
      "chunk_id": 5
    }
  ],
  "confidence": 0.85,
  "language": "fr",
  "processing_time_ms": 1250.5
}
```

**Status Codes:**
- `200`: Success
- `400`: Bad request or system not indexed
- `500`: Internal server error

---

### Index Documents

#### POST `/index`
Index documents from a directory for retrieval.

**Request Body:**
```json
{
  "documents_path": "./data/documents"
}
```

**Parameters:**
- `documents_path` (string, optional): Path to documents directory. Uses default if not provided.

**Response:**
```json
{
  "status": "success",
  "num_documents": 25,
  "num_chunks": 1250,
  "message": "Successfully indexed 25 documents"
}
```

**Status Codes:**
- `200`: Success
- `400`: Invalid path or no documents found
- `500`: Indexing error

---

### Upload Document

#### POST `/upload`
Upload a single document for indexing.

**Request:**
- Content-Type: `multipart/form-data`
- Field: `file` (file upload)

**Supported formats:**
- PDF (.pdf)
- Word (.docx, .doc)
- Text (.txt)

**Response:**
```json
{
  "status": "success",
  "filename": "nouveau_document.pdf",
  "path": "C:\\TuniSpeak\\data\\documents\\nouveau_document.pdf",
  "message": "File nouveau_document.pdf uploaded successfully. Run /index to index it."
}
```

**Status Codes:**
- `200`: Success
- `500`: Upload error

---

### List Documents

#### GET `/documents`
List all documents in the system.

**Response:**
```json
{
  "documents": [
    {
      "filename": "reglement.pdf",
      "path": "C:\\TuniSpeak\\data\\documents\\reglement.pdf",
      "size": 245678
    }
  ],
  "count": 1
}
```

**Status Codes:**
- `200`: Success
- `500`: Error listing documents

---

## Error Response Format

```json
{
  "detail": "Error message describing what went wrong"
}
```

## Rate Limiting

Currently no rate limiting implemented. Recommended for production.

## CORS

CORS is enabled for all origins in development. Restrict in production.

## Examples

### Using curl

**Ask a question:**
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Comment m'\''inscrire?",
    "top_k": 3
  }'
```

**Upload a document:**
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@document.pdf"
```

**Index documents:**
```bash
curl -X POST "http://localhost:8000/index" \
  -H "Content-Type: application/json" \
  -d '{
    "documents_path": "./data/documents"
  }'
```

### Using Python requests

```python
import requests

# Ask a question
response = requests.post(
    "http://localhost:8000/ask",
    json={
        "question": "Comment m'inscrire?",
        "language": "fr",
        "top_k": 3
    }
)
result = response.json()
print(result["answer"])

# Upload a document
with open("document.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/upload",
        files={"file": f}
    )
print(response.json())
```

### Using JavaScript fetch

```javascript
// Ask a question
fetch('http://localhost:8000/ask', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    question: "Comment m'inscrire?",
    top_k: 3
  })
})
.then(response => response.json())
.then(data => console.log(data.answer));

// Upload a document
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:8000/upload', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));
```

## Best Practices

1. **Language Detection**: Let the system auto-detect language unless you need to force a specific language
2. **top_k**: Use 3-5 for good balance between context and response time
3. **Error Handling**: Always check status codes and handle errors gracefully
4. **Indexing**: Re-index after uploading new documents
5. **Monitoring**: Track `processing_time_ms` to monitor performance

## Versioning

Current API version: v0.1.0

Future versions will be accessible via `/api/v1/` prefix.
