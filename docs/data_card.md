# TuniSpeak Data Card

## Dataset Description

### Dataset Summary
TuniSpeak uses a corpus of institutional documents and FAQ data to provide question-answering services for student services. The data is trilingual (French, Arabic, Tunisian Darija) and covers academic regulations, procedures, and frequently asked questions.

### Languages
- **French (FR)**: Primary administrative language
- **Arabic (AR)**: Official language, formal documents
- **Tunisian Darija (TN)**: Colloquial dialect, student queries

### Data Sources

#### 1. Institutional Documents
- **Type**: PDF, Word documents
- **Content**: 
  - Academic regulations
  - Administrative procedures
  - Service guidelines
  - Policy documents
- **Size**: Variable (estimated 50-200 documents)
- **Format**: Primarily text, some scanned documents requiring OCR
- **Languages**: Primarily FR and AR, limited TN

#### 2. FAQ Database
- **Type**: Structured Q&A pairs
- **Content**: Common student questions and official answers
- **Size**: 1000-3000 pairs
- **Format**: JSON or CSV
- **Languages**: Mixed FR/AR/TN
- **Annotations**: 
  - Question text
  - Answer text
  - Source document reference
  - Language label
  - Topic/category (optional)

#### 3. Metadata
- **Document ID**: Unique identifier
- **Filename**: Original file name
- **Source**: Document type/category
- **Date**: Creation/modification date (if available)
- **Language**: Primary language(s)
- **Page numbers**: For citation purposes

## Data Collection

### Collection Process
1. **Document Gathering**: 
   - Collected from institutional archives
   - Provided by administrative departments
   - Curated by domain experts

2. **FAQ Compilation**:
   - Historical student support tickets
   - Common inquiries from help desk
   - Official responses vetted by staff

3. **Annotation**:
   - Language labels assigned
   - Topic categories added
   - Source references validated

### Collection Timeline
- Data collection period: [To be specified]
- Last update: [To be specified]
- Refresh frequency: Quarterly or as needed

### Data Providers
- University administration
- Student services department
- Academic affairs office
- IT support team

## Data Preprocessing

### Cleaning Steps
1. **Text Extraction**:
   - PDF text extraction using pdfplumber
   - OCR for scanned documents (pytesseract)
   - Word document parsing (python-docx)

2. **Normalization**:
   - Remove excessive whitespace
   - Normalize line breaks
   - Remove special characters (selective)
   - Light Darija normalization

3. **Chunking**:
   - Split documents into 512-character chunks
   - 50-character overlap between chunks
   - Preserve sentence boundaries when possible

4. **Quality Control**:
   - Remove empty chunks
   - Filter very short chunks (< 50 chars)
   - Validate encoding (UTF-8)

### Augmentation
- None applied in Silver level
- Future: Back-translation, paraphrasing

## Data Statistics

### Document Corpus
- **Total Documents**: [To be measured]
- **Total Chunks**: [To be measured]
- **Average Document Length**: [To be measured]
- **Language Distribution**:
  - French: ~60-70%
  - Arabic: ~30-35%
  - Darija: ~5-10% (estimated)

### FAQ Dataset
- **Total Q&A Pairs**: 1000-3000
- **Language Distribution**:
  - French questions: ~50%
  - Arabic questions: ~30%
  - Darija questions: ~20%

### Vocabulary
- **Unique Tokens**: [To be measured]
- **French Vocabulary**: [To be measured]
- **Arabic Vocabulary**: [To be measured]
- **Mixed/Darija Tokens**: [To be measured]

## Data Quality

### Known Issues
1. **OCR Errors**: Some scanned documents may have recognition errors
2. **Language Mixing**: Code-switching within documents
3. **Inconsistent Formatting**: Various document templates
4. **Missing Metadata**: Some documents lack complete metadata
5. **Darija Variability**: No standard orthography for Darija

### Quality Assurance
- Manual review of random sample (10%)
- Automated checks for encoding issues
- Validation of source references
- Cross-check with official sources

## Privacy and Ethics

### Personal Information
- **PII Status**: Documents should not contain personal student information
- **Anonymization**: Any names/IDs must be redacted
- **Review Process**: Manual audit for sensitive content

### Sensitive Content
- **Financial Information**: Excluded
- **Health Records**: Excluded
- **Disciplinary Records**: Excluded
- **Public Information Only**: Regulations, procedures, general policies

### Access Control
- **Internal Use**: Restricted to institutional systems
- **Access Levels**: Role-based permissions
- **Audit Logs**: Track document access

## Bias Considerations

### Representation Bias
- **Language Balance**: FR over-represented vs TN
- **Topic Coverage**: May favor certain departments
- **Temporal Bias**: Recent regulations over historical ones

### Darija Representation
- **Limited Presence**: Less formal documentation in Darija
- **Orthographic Variance**: Multiple spellings for same words
- **Regional Variants**: May favor specific Tunisian regions

### Mitigation Strategies
1. Actively collect more Darija content
2. Balance topic representation
3. Regular evaluation by language group
4. User feedback collection
5. Red-teaming for bias detection

## Maintenance

### Update Schedule
- **Regular Updates**: Quarterly
- **Ad-hoc Updates**: When regulations change
- **Reindexing**: After each update

### Versioning
- Track dataset versions
- Document changes between versions
- Maintain backward compatibility

### Feedback Loop
- User corrections integrated
- Staff annotations added
- Failed queries analyzed

## Limitations

1. **Coverage**: Limited to available institutional documents
2. **Freshness**: Information may be outdated between updates
3. **Darija**: Limited training data for dialect
4. **Ambiguity**: Some procedures may have multiple interpretations
5. **Completeness**: Not all student questions may be answerable

## Intended Use

### Appropriate Uses
- Answering factual questions about procedures
- Providing guidance on regulations
- Directing students to relevant policies
- Supporting staff with information retrieval

### Inappropriate Uses
- Making official decisions
- Replacing human judgment
- Handling exceptions to policies
- Processing appeals or complaints

## Citation

If using this dataset, please cite:
```
TuniSpeak Dataset (2025)
Institutional Q&A Corpus for Multilingual Student Services
[Institution Name]
```

## Contact

For data access, questions, or corrections:
- Data Team: [contact email]
- Technical Support: [contact email]

**Last Updated**: November 2025
