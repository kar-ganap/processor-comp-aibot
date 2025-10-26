# AIBot Architecture

This document describes the architecture and data flow of the AIBot competitive analysis system.

## Table of Contents
- [High-Level Architecture](#high-level-architecture)
- [Model Training vs Inference](#model-training-vs-inference)
- [Web Processing Pipeline](#web-processing-pipeline)
- [YouTube Processing Pipeline](#youtube-processing-pipeline)
- [Data Flow](#data-flow)
- [Key Components](#key-components)

---

## High-Level Architecture

The system follows a multi-stage pipeline architecture, processing both web and YouTube sources independently before collating results.

```mermaid
graph TB
    subgraph Input
        A[Processor List<br/>Intel: i9-14900K, i7-13700K, etc.<br/>AMD: Ryzen 9 7950X, etc.]
    end

    subgraph "Search & Discovery"
        B[Web Search<br/>Google Search API]
        C[YouTube Search<br/>YouTube Data API]
        D[Prioritize Sources<br/>Preferred domains/channels]
    end

    subgraph "Content Acquisition"
        E[Web Scraping<br/>Selenium + BeautifulSoup]
        F[Video Processing<br/>Download + Extract Frames + Transcribe]
    end

    subgraph "AI/ML Processing"
        G[Barplot Detection<br/>Pre-trained CNN Model]
        H[OCR<br/>Google Cloud Vision]
        I[GPT-4 Summarization<br/>OpenAI API]
    end

    subgraph "Data Collation"
        J[Benchmark Extraction<br/>Parse numbers & metrics]
        K[Deduplication & Validation]
        L[Cross-source Aggregation]
    end

    subgraph Output
        M[Excel Report<br/>Competitive Analysis Summary]
    end

    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M

    style A fill:#e1f5ff
    style M fill:#d4edda
    style G fill:#fff3cd
    style H fill:#fff3cd
    style I fill:#fff3cd
```

---

## Model Training vs Inference

The barplot detection system uses a pre-trained neural network. This diagram shows the separation between model training (one-time) and inference (runtime).

```mermaid
graph TB
    subgraph "Model Training (One-Time)"
        T1[Training Dataset<br/>Labeled benchmark images<br/>barplots vs non-barplots]
        T2[Base Model<br/>MobileNetV2<br/>Pre-trained on ImageNet]
        T3[Fine-Tuning<br/>Transfer Learning<br/>Freeze early layers<br/>Train classification head]
        T4[Validation<br/>Evaluate on test set<br/>Precision/Recall metrics]
        T5[Save Weights<br/>barplot_prediction.hdf5<br/>14MB model file]

        T1 --> T3
        T2 --> T3
        T3 --> T4
        T4 --> T5
    end

    subgraph "Inference (Runtime)"
        I1[Input Images<br/>From web/video frames]
        I2[Load Model<br/>MobileNetV2 architecture<br/>+ saved weights]
        I3[Preprocessing<br/>Resize to 224x224<br/>Normalize pixels]
        I4[Prediction<br/>Binary classification<br/>threshold = 0.5]
        I5[Classification<br/>Barplot / Not Barplot]

        I1 --> I3
        I2 --> I4
        I3 --> I4
        I4 --> I5
    end

    T5 -.->|Loads weights| I2

    style T5 fill:#d4edda
    style I2 fill:#fff3cd
    style T3 fill:#f8d7da
```

**Key Points:**
- **Training**: One-time fine-tuning of MobileNetV2 on benchmark chart dataset
- **Inference**: Runtime classification using pre-trained weights from `data/models/barplot_prediction.hdf5`
- **Transfer Learning**: Base model frozen, only classification layers trained
- **Binary Classification**: Distinguishes benchmark charts from other images

---

## Web Processing Pipeline

Web sources are processed by scraping HTML pages and extracting static images.

```mermaid
graph LR
    subgraph "Web Pipeline"
        W1[Search Results<br/>Google Search<br/>for processor reviews]
        W2[Domain Prioritization<br/>anandtech, tomshardware,<br/>pcmag, digitaltrends, etc.]
        W3[robots.txt Check<br/>Verify scraping allowed]
        W4[Selenium Scraping<br/>Render JavaScript<br/>Extract HTML]
        W5[Image Extraction<br/>Download all images<br/>from article]
        W6[Text Extraction<br/>Article body text<br/>+ metadata]
        W7[Barplot Detection<br/>ML model classifies<br/>each image]
        W8[OCR Processing<br/>Google Cloud Vision<br/>extract text from charts]
        W9[GPT-4 Analysis<br/>Summarize benchmarks<br/>+ test conditions]
        W10[Structured Data<br/>Benchmark results<br/>+ metadata]

        W1 --> W2
        W2 --> W3
        W3 --> W4
        W4 --> W5
        W4 --> W6
        W5 --> W7
        W7 -->|Barplots only| W8
        W6 --> W9
        W8 --> W9
        W9 --> W10
    end

    style W7 fill:#fff3cd
    style W8 fill:#fff3cd
    style W9 fill:#fff3cd
```

**Web Processing Characteristics:**
- **Static Content**: Images are directly available in HTML
- **Text Available**: Full article text extracted from page
- **Immediate Processing**: No video download/conversion needed
- **Timeout**: 15-minute timeout per URL (900 seconds)
- **Robots.txt Compliance**: Checks before scraping

---

## YouTube Processing Pipeline

YouTube sources require video download, frame extraction, and audio transcription.

```mermaid
graph LR
    subgraph "YouTube Pipeline"
        Y1[YouTube Search<br/>YouTube Data API<br/>processor comparisons]
        Y2[Channel Prioritization<br/>Dave2D, Hardware Canucks,<br/>Just Josh, etc.]
        Y3[Video Download<br/>pytube library<br/>download full video]
        Y4[Frame Extraction<br/>Sample every 5 seconds<br/>~150 frames per video]
        Y5[Audio Extraction<br/>Extract audio track<br/>from video]
        Y6[Transcription<br/>Google Cloud Speech<br/>speech-to-text]
        Y7[Barplot Detection<br/>ML model on<br/>extracted frames]
        Y8[OCR on Frames<br/>Google Cloud Vision<br/>on detected barplots]
        Y9[GPT-4 Analysis<br/>Combine transcript<br/>+ OCR results]
        Y10[Structured Data<br/>Benchmark results<br/>+ video metadata]

        Y1 --> Y2
        Y2 --> Y3
        Y3 --> Y4
        Y3 --> Y5
        Y5 --> Y6
        Y4 --> Y7
        Y7 -->|Barplot frames| Y8
        Y6 --> Y9
        Y8 --> Y9
        Y9 --> Y10
    end

    style Y4 fill:#e1f5ff
    style Y6 fill:#e1f5ff
    style Y7 fill:#fff3cd
    style Y8 fill:#fff3cd
    style Y9 fill:#fff3cd
```

**YouTube Processing Characteristics:**
- **Video Download**: Full video downloaded via pytube
- **Frame Sampling**: Extract frame every 5 seconds (not every frame)
- **Audio Transcription**: Speech-to-text provides context
- **Multiple Barplots**: Videos often contain multiple benchmark charts
- **Higher Processing Time**: Download + extraction + transcription
- **Rich Context**: Transcript provides test methodology details

---

## Data Flow

End-to-end data transformation from input to output.

```mermaid
graph TD
    subgraph "Input Configuration"
        C1[config.yml<br/>Processor lists<br/>Preferred sources<br/>Settings]
        C2[.env<br/>API Credentials<br/>OpenAI, Google Cloud,<br/>YouTube]
    end

    subgraph "Search Phase"
        S1[Web Search<br/>~10-20 URLs per processor]
        S2[YouTube Search<br/>~5-10 videos per processor]
        S3[Search Results<br/>Combined URL/video list]
    end

    subgraph "Acquisition Phase"
        A1[Web Pages<br/>HTML + Images]
        A2[Video Files<br/>MP4 downloads]
        A3[Extracted Assets<br/>Images: ~50-200<br/>Frames: ~150 per video<br/>Audio: WAV files]
    end

    subgraph "Processing Phase"
        P1[Image Classification<br/>Barplot detection<br/>~20-30% positive rate]
        P2[OCR Results<br/>Text from charts<br/>processor names, scores]
        P3[Transcripts<br/>Video narration text<br/>test conditions]
        P4[Raw Text<br/>Article body<br/>context & methodology]
    end

    subgraph "AI Analysis Phase"
        AI1[GPT-4 Prompts<br/>Extract test conditions<br/>23 parameters per source]
        AI2[Benchmark Extraction<br/>Parse numbers<br/>Game/app names<br/>FPS/score values]
        AI3[Validation<br/>Deduplicate<br/>Cross-check sources]
    end

    subgraph "Output Phase"
        O1[Structured Data<br/>Pandas DataFrames<br/>Benchmark tables]
        O2[Excel Workbook<br/>Multiple sheets:<br/>- Summary<br/>- By processor<br/>- By test]
        O3[Metadata<br/>Source URLs<br/>Dates<br/>Authors]
    end

    C1 --> S1
    C1 --> S2
    C2 --> S1
    C2 --> S2

    S1 --> S3
    S2 --> S3

    S3 --> A1
    S3 --> A2
    A1 --> A3
    A2 --> A3

    A3 --> P1
    P1 --> P2
    A2 --> P3
    A1 --> P4

    P2 --> AI1
    P3 --> AI1
    P4 --> AI1
    AI1 --> AI2
    AI2 --> AI3

    AI3 --> O1
    O1 --> O2
    S3 --> O3
    O3 --> O2

    style C1 fill:#e1f5ff
    style C2 fill:#f8d7da
    style O2 fill:#d4edda
    style AI1 fill:#fff3cd
    style P1 fill:#fff3cd
```

---

## Key Components

### 1. Search & Discovery
- **`web_search.py`**: Google Search integration for finding processor reviews
- **`video_search.py`**: YouTube Data API for finding comparison videos
- **`prioritize_web_scrape_domains.py`**: Ranks URLs by preferred domains
- **`prioritize_video_scrape_domains.py`**: Ranks videos by preferred channels

### 2. Content Acquisition

#### Web Path
- **`scrape_web.py`**: Selenium-based web scraper with 15-min timeout
- **`get_static_images.py`**: Downloads images from web pages
- **`get_text_in_reviews.py`**: Extracts article text content
- **`check_robots.py`**: Validates robots.txt compliance

#### YouTube Path
- **`process_videos.py`**: Orchestrates video download and processing
- **`extract_frames_from_video.py`**: Samples frames at 5-second intervals
- **`convert_speech_to_text.py`**: Google Cloud Speech API transcription

### 3. AI/ML Components

#### Barplot Detection (Transfer Learning)
- **`barplot_prediction_after_training.py`**: Model architecture and training code
- **`barplot_on_web.py`**: Inference on web images
- **`barplot_on_videoframe.py`**: Inference on video frames
- **`data/models/barplot_prediction.hdf5`**: Pre-trained MobileNetV2 weights (14MB)
- **Architecture**: MobileNetV2 base + custom classification head
- **Training**: Fine-tuned on labeled benchmark charts
- **Inference**: Binary classification (barplot vs non-barplot)

#### OCR Processing
- **`convert_image_to_text.py`**: Google Cloud Vision API integration
- **Preprocessing**: Error correction for common OCR mistakes (i9 vs l9, etc.)
- **Output**: Structured text lines with spatial ordering

#### GPT-4 Analysis
- **`get_responses_test_conditions.py`**: Extracts 23 test parameters
- **`gpt_wrapper_web.py`**: Summarizes web benchmark results
- **`gpt_wrapper_video.py`**: Summarizes video benchmark results
- **Model**: GPT-4 for complex extraction, GPT-3.5-turbo for simpler tasks

### 4. Data Processing

#### Benchmark Extraction
- **`extract_benchmarking_info.py`**: Parses benchmark numbers from OCR text
- **`collate_test_conditions.py`**: Aggregates test configuration data
- **`collate_benchmark_comparisons.py`**: Combines results across sources

#### Validation & Deduplication
- **`useful_benchmark_identify_web.py`**: Filters relevant web benchmarks
- **`useful_benchmark_identify_video.py`**: Filters relevant video benchmarks

### 5. Output Generation
- **`prepare_meta_spreadsheet_for_finalresults.py`**: Organizes data for Excel
- **`final_spreadsheet_write.py`**: Generates multi-sheet Excel workbook
- **`write_excel_file.py`**: Excel formatting utilities

### 6. Utilities
- **`cleanup.py`**: Manages temporary files and cleanup
- **`get_page_metadata.py`**: Extracts URL/video metadata

---

## Processing Flow Summary

### Input → Output Timeline

1. **Configuration** (Seconds)
   - Load processor list from config.yml
   - Load API credentials from .env

2. **Search** (1-2 minutes)
   - Google Search: ~10-20 URLs per processor
   - YouTube Search: ~5-10 videos per processor
   - Total: ~50-100 sources to process

3. **Web Scraping** (15-60 minutes)
   - 15-minute timeout per URL
   - Extract images and text
   - ~50-200 images collected

4. **Video Processing** (30-120 minutes)
   - Download videos (~5-10 GB total)
   - Extract frames (every 5 seconds)
   - Transcribe audio
   - ~150 frames per video

5. **Barplot Detection** (5-10 minutes)
   - ML inference on all images/frames
   - ~20-30% identified as barplots
   - ~50-100 barplots detected

6. **OCR Processing** (10-20 minutes)
   - Google Cloud Vision on each barplot
   - Extract text lines from charts

7. **GPT-4 Analysis** (15-30 minutes)
   - Extract test conditions (23 parameters)
   - Summarize benchmarks
   - Parse performance numbers

8. **Data Collation** (5-10 minutes)
   - Deduplicate results
   - Validate data quality
   - Cross-reference sources

9. **Excel Generation** (1-2 minutes)
   - Create workbook
   - Multiple sheets
   - Format and style

**Total Processing Time**: 2-6 hours depending on:
- Number of processors
- Number of sources found
- API rate limits
- Network speed

---

## Design Decisions

### Why Separate Web and YouTube Pipelines?

**Different Content Types**:
- Web: Static images + text articles
- YouTube: Videos requiring frame extraction + audio transcription

**Different Processing Needs**:
- Web: Immediate image access
- YouTube: Download → Extract → Transcribe workflow

**Different Metadata**:
- Web: Author, publication date, domain
- YouTube: Channel, video duration, view count

### Why Frame Sampling (Every 5 Seconds)?

**Efficiency**:
- Full frame rate (30 fps) = 1800 frames/minute
- Sampled rate (0.2 fps) = 12 frames/minute
- 99.3% reduction in frames to process

**Effectiveness**:
- Benchmark charts typically shown for 5+ seconds
- Guarantees at least one frame captures each chart
- Reduces processing time from hours to minutes

### Why MobileNetV2 for Barplot Detection?

**Efficiency**:
- Smaller model size (14MB vs 100MB+ for ResNet50)
- Faster inference (important for 100s of images)
- Lower memory requirements

**Effectiveness**:
- Transfer learning from ImageNet
- High accuracy on binary classification
- Proven architecture for image classification

### Why GPT-4 for Summarization?

**Complex Reasoning**:
- Requires understanding context across multiple data sources
- Needs to infer test conditions from narrative text
- Must disambiguate conflicting information

**Structured Extraction**:
- 23 specific test parameters to extract
- Requires consistent formatting
- Better results than regex/rule-based parsing

---

## Future Architecture Improvements

### Potential Enhancements

1. **Parallel Processing**
   - Process multiple sources concurrently
   - Reduce total pipeline time from hours to minutes

2. **Caching Layer**
   - Cache API responses (Google Search, YouTube)
   - Cache OCR results
   - Reduce redundant API calls

3. **Incremental Updates**
   - Only process new sources since last run
   - Checkpoint/resume capability
   - Avoid re-processing entire dataset

4. **Model Improvements**
   - Fine-tune on larger dataset
   - Multi-class classification (different chart types)
   - Object detection for precise chart localization

5. **Data Validation**
   - Automated anomaly detection
   - Cross-source consistency checks
   - Confidence scoring for results

---

## Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Search** | Google Search API, YouTube Data API | Source discovery |
| **Scraping** | Selenium, BeautifulSoup | Web content extraction |
| **Video** | pytube, MoviePy | Video download and processing |
| **ML** | TensorFlow, MobileNetV2 | Barplot detection |
| **OCR** | Google Cloud Vision | Text extraction from images |
| **Speech** | Google Cloud Speech | Audio transcription |
| **AI** | OpenAI GPT-4 | Benchmark summarization |
| **Data** | Pandas, NumPy | Data processing |
| **Output** | OpenPyXL | Excel generation |
| **Config** | PyYAML, python-dotenv | Configuration management |

