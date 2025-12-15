# 🎓 TuniSpeak - AI Academic Assistant

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.124.4-009688.svg)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **TuniSpeak** is an intelligent, multilingual Question-Answering system designed specifically for ESPRIT University. It provides academic assistance through advanced NLP, semantic search, and AI-powered responses with support for French, Arabic, and Tunisian Darija.

![TuniSpeak Banner](https://via.placeholder.com/1200x300/667eea/ffffff?text=TuniSpeak+-+AI+Academic+Assistant)

## ✨ Key Features

### 🌍 **Multilingual Support**
- **French**: Academic formal style with pedagogical clarity
- **Arabic**: Modern standard with appropriate academic terminology
- **Tunisian Darija**: Full understanding with clear French responses

### 🔍 **Advanced Retrieval System**
- **Hybrid Search**: Combines dense vector search (FAISS) with BM25 keyword matching
- **Semantic Understanding**: Powered by Sentence-Transformers
- **Source Attribution**: Every answer cites its source documents
- **Re-ranking**: Optimizes result relevance

### 📚 **Document Processing**
- PDF, Word (.docx), and Text file support
- OCR capabilities with Tesseract
- Automatic text extraction and chunking
- Intelligent document indexing

### 💎 **4-Tier Subscription Model**

| Tier | Price | Model | Queries/Month | Features |
|------|-------|-------|---------------|----------|
| 🥉 **Bronze** | $9.99 | TF-IDF | 1,000 | Basic keyword search |
| 🥈 **Silver** | $29.99 | GPT-3.5 Turbo | 5,000 | Semantic search + Guardrails |
| 🥇 **Gold** | $79.99 | GPT-4 | 20,000 | Fine-tuned multilingual |
| 💎 **Platinum** | $199.99 | GPT-4o | Unlimited | RAG + Knowledge distillation |

### 🛡️ **Enterprise-Ready**
- JWT-based authentication
- Stripe payment integration
- Usage tracking and quotas
- Rate limiting per tier
- RESTful API with FastAPI
- SQLite database with SQLAlchemy

## 🚀 Quick Start

### Prerequisites

- Python 3.12 or higher
- pip package manager
- OpenAI API key (optional for LLM features)
- Stripe API keys (for payment features)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/abdeslemlegdim/tunispeak.git
cd tunispeak
```

2. **Run the installation script (Windows)**
```bash
.\install.bat
```

Or manually:
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
copy .env.example .env
notepad .env
```

Add your API keys:
```env
OPENAI_API_KEY=your_openai_key_here
STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key
STRIPE_PUBLIC_KEY=pk_test_your_stripe_public_key
```

4. **Initialize the database**
```bash
python scripts/init_database.py
```

5. **Index your documents**
```bash
# Add documents to data/documents/ folder
.\index_docs.bat
# Or manually:
python scripts/index_documents.py
```

6. **Start the server**
```bash
.\start_server.bat
# Or manually:
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

7. **Open your browser**
```
http://localhost:8000
```

## 📖 Usage

### Web Interface
Access the web interface at `http://localhost:8000` to:
- Register and login
- Choose subscription tier
- Ask questions in French, Arabic, or Darija
- View source attributions
- Manage your account

### API Endpoints

#### Authentication
```bash
# Register
POST /api/auth/register
{
  "email": "user@example.com",
  "password": "securepassword",
  "full_name": "John Doe"
}

# Login
POST /api/auth/login
{
  "username": "user@example.com",
  "password": "securepassword"
}
```

#### Question-Answering
```bash
# Ask a question
POST /api/qa/ask
Authorization: Bearer <your_token>
{
  "question": "Comment s'inscrire aux cours?",
  "language": "fr"
}
```

#### Payment
```bash
# Create checkout session
POST /api/payments/create-checkout-session
Authorization: Bearer <your_token>
{
  "tier": "silver"
}
```

## 📁 Project Structure

```
tunispeak/
├── src/
│   ├── api/                # FastAPI routes and endpoints
│   ├── auth/              # Authentication service (JWT)
│   ├── database/          # SQLAlchemy models
│   ├── evaluation/        # Metrics and evaluation
│   ├── ingestion/         # Document processing
│   ├── language/          # Language detection
│   ├── payments/          # Stripe integration
│   ├── qa/                # Question-answering system
│   ├── retrieval/         # Hybrid retrieval (FAISS + BM25)
│   ├── tiers/             # 4-tier QA implementations
│   ├── ui/                # Web interface (HTML/CSS/JS)
│   └── config.py          # Configuration settings
├── scripts/
│   ├── init_database.py   # Database initialization
│   ├── index_documents.py # Document indexing
│   ├── compare_models.py  # Model comparison
│   └── test_qa.py         # QA system testing
├── data/
│   ├── documents/         # PDF, Word, TXT files
│   ├── faq/               # FAQ data
│   └── index/             # FAISS index storage
├── docs/                  # Documentation
├── tests/                 # Unit and integration tests
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework
- **Python 3.12**: Latest Python features
- **Uvicorn**: ASGI server

### Machine Learning & NLP
- **Transformers**: Hugging Face library
- **Sentence-Transformers**: Multilingual embeddings
- **FAISS**: Facebook AI Similarity Search
- **OpenAI GPT**: GPT-3.5, GPT-4, GPT-4o
- **spaCy**: NLP processing
- **NLTK**: Natural language toolkit

### Document Processing
- **pdfplumber**: PDF extraction
- **python-docx**: Word document processing
- **pytesseract**: OCR capabilities
- **Pillow**: Image processing

### Database & Authentication
- **SQLAlchemy**: ORM
- **SQLite**: Database
- **python-jose**: JWT tokens
- **passlib**: Password hashing

### Payments
- **Stripe**: Payment processing

### Vector Search
- **FAISS**: Fast similarity search
- **rank-bm25**: BM25 ranking

## ⚙️ Configuration

Edit `src/config.py` or use environment variables:

```python
# API Configuration
api_host = "0.0.0.0"
api_port = 8000

# OpenAI
openai_api_key = "your_key"
openai_model = "gpt-3.5-turbo"

# Embeddings
embedding_model = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"

# Retrieval
top_k_retrieval = 10
top_k_rerank = 3
chunk_size = 512

# Languages
supported_languages = "fr,ar,tn"
```

## 🧪 Testing

### Run unit tests
```bash
pytest tests/
```

### Test QA system
```bash
python scripts/test_qa.py
```

### Compare models
```bash
python scripts/compare_models.py
```

### Evaluate performance
```bash
python scripts/evaluate.py
```

## 📊 Model Comparison

Compare different retrieval approaches:
```bash
.\compare_models.bat
```

This will test:
- Keyword-only (BM25)
- Semantic-only (Dense)
- Hybrid (BM25 + Dense + Re-ranking)

## 🔧 Development

### Install development dependencies
```bash
pip install -r requirements.txt
pip install black flake8 isort pytest
```

### Code formatting
```bash
black src/ tests/
isort src/ tests/
flake8 src/ tests/
```

### Pre-commit hooks
```bash
pre-commit install
```

## 🌐 Deployment

### Docker (Coming Soon)
```bash
docker build -t tunispeak .
docker run -p 8000:8000 tunispeak
```

### Azure/AWS
See deployment guides in `docs/deployment/`

## 📝 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Contribution Guidelines
- Follow PEP 8 style guide
- Add tests for new features
- Update documentation
- Ensure all tests pass

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **ESPRIT University** - For academic collaboration
- **Hugging Face** - For Transformers library
- **OpenAI** - For GPT models
- **Facebook AI** - For FAISS library
- **FastAPI** - For the amazing framework

## 📧 Contact

**Project Maintainer**: Your Name  
**Email**: your.email@example.com  
**LinkedIn**: [Your LinkedIn](https://linkedin.com/in/yourprofile)  
**Project Link**: [https://github.com/abdeslemlegdim/tunispeak](https://github.com/abdeslemlegdim/tunispeak)

## 🗺️ Roadmap

- [ ] Docker containerization
- [ ] Kubernetes deployment
- [ ] GraphQL API
- [ ] Voice input support
- [ ] Mobile app (iOS/Android)
- [ ] Admin dashboard
- [ ] Advanced analytics
- [ ] Multi-tenant support
- [ ] Custom model fine-tuning
- [ ] Webhook integrations

## 📈 Performance

- **Query Response Time**: < 2s (average)
- **Document Indexing**: ~100 pages/minute
- **Concurrent Users**: 100+ (with proper scaling)
- **Uptime**: 99.9% target

## 🐛 Known Issues

- `fasttext` requires C++ compiler on Windows (optional dependency)
- Large PDF files (>100MB) may require additional memory
- OCR processing can be slow on high-resolution scans

## 💡 Tips

1. **Better Results**: Add more domain-specific documents to `data/documents/`
2. **Performance**: Use SSD for FAISS index storage
3. **Accuracy**: Fine-tune the embedding model on your domain
4. **Costs**: Monitor OpenAI API usage to control costs

---

<div align="center">

**Made with ❤️ for ESPRIT University**

⭐ Star this repo if you find it helpful!

</div>

