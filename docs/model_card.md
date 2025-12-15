# TuniSpeak Model Card

## Model Details

### Model Information
- **Model Name**: TuniSpeak Q&A Assistant
- **Version**: 0.1.0 (Silver Level)
- **Model Type**: Hybrid Retrieval-Augmented Generation (RAG)
- **Languages**: French (FR), Arabic (AR), Tunisian Darija (TN)
- **Domain**: Student Services & Academic Regulations

### Architecture Components

1. **Document Processing**
   - PDF/Word document ingestion with OCR support
   - Text chunking with configurable size (default: 512 chars, 50 overlap)
   - Metadata extraction for source attribution

2. **Retrieval System (Silver Level)**
   - **Sparse Retrieval**: BM25 (Okapi variant)
   - **Dense Retrieval**: Multilingual Sentence Transformers
     - Model: `paraphrase-multilingual-mpnet-base-v2`
     - Dimensions: 768
   - **Re-ranking**: Cross-encoder for final ranking
     - Model: `ms-marco-MiniLM-L-12-v2`
   - **Hybrid Scoring**: Weighted combination (BM25: 30%, Dense: 70%)

3. **Question Answering**
   - **Primary**: OpenAI GPT-3.5-turbo (or compatible)
   - **Fallback**: Extractive QA from top-ranked document
   - **Temperature**: 0.3 (low for deterministic answers)
   - **Max Tokens**: 500

4. **Language Detection**
   - Automatic language detection (FR/AR/Darija)
   - Darija-specific pattern matching
   - Light normalization for Tunisian dialect

## Intended Use

### Primary Use Cases
- Answering student questions about academic procedures
- Providing information on institutional regulations
- Multilingual support for diverse student population
- Source attribution for transparency

### Target Users
- University students
- Academic staff
- Administrative personnel

### Out-of-Scope Use
- Medical or legal advice
- Personal data processing
- Real-time emergency responses
- Content outside institutional documents

## Training Data

### Data Sources
- Internal university regulations (PDF/Word)
- Student services FAQ (1000-3000 Q&A pairs)
- Administrative procedures documentation
- Multilingual content (FR/AR/Darija)

### Data Preprocessing
- OCR for scanned documents
- Text normalization and cleaning
- Chunking with overlap preservation
- Metadata enrichment

### Data Splits
- Training: N/A (retrieval-based, not fine-tuned)
- Validation: 200 Q&A pairs for evaluation
- Test: 100 Q&A pairs for final assessment

## Performance

### Retrieval Metrics (Silver Level)
- **Recall@5**: Target > 0.85
- **Recall@10**: Target > 0.92
- **MRR**: Target > 0.75
- **nDCG@5**: Target > 0.80

### QA Metrics
- **F1 Score**: Target > 0.70
- **Exact Match**: Target > 0.45
- **Source Attribution Rate**: Target > 0.90

### Calibration
- **Brier Score**: Target < 0.20
- **ECE**: Target < 0.15

### Performance
- **Average Latency**: Target < 2000ms
- **P95 Latency**: Target < 3000ms

## Limitations

### Technical Limitations
- Requires indexed documents to function
- Limited to information in source documents
- May struggle with highly specialized terminology
- Darija support limited by pattern matching

### Language Limitations
- Darija detection may have false positives/negatives
- Mixed-script text can be challenging
- Arabic diacritics not fully normalized
- Code-switching between languages may confuse detector

### Domain Limitations
- Cannot answer questions outside document scope
- No real-time information updates
- Limited reasoning for complex multi-step questions
- Cannot handle ambiguous or unclear questions well

## Ethical Considerations

### Bias and Fairness
- **Language Bias**: Darija may have lower performance than FR/AR
- **Document Bias**: Limited to institutional perspective
- **Testing**: Regular evaluation across language groups
- **Mitigation**: Ongoing red-teaming and user feedback

### Privacy and Security
- **Data Confidentiality**: Internal documents may contain sensitive info
- **Access Control**: Implement role-based access
- **Logging**: Sanitize logs to remove personal information
- **Compliance**: Adhere to institutional data policies

### Transparency
- **Source Attribution**: Always cite source documents
- **Confidence Scores**: Provide uncertainty estimates
- **Abstention**: System declines to answer when confidence is low
- **Fallback**: Clear indication when using fallback mode

## Recommendations

### Deployment
- Start with controlled pilot group
- Monitor performance across languages
- Collect user feedback systematically
- Regular re-indexing of documents

### Monitoring
- Track latency and throughput
- Monitor confidence score distributions
- Analyze failure cases by language
- Regular evaluation on test set

### Improvements (Future)
- Fine-tune encoders on domain data (Gold level)
- Implement better Darija normalization
- Add conversation history support
- Develop smaller distilled model (Platinum level)

## References

- Sentence Transformers: https://www.sbert.net/
- BM25: Robertson & Zaragoza (2009)
- RAG: Lewis et al. (2020)
- Calibration: Guo et al. (2017)

## Contact

For questions or issues, contact the TuniSpeak development team.

**Last Updated**: November 2025
