# Training Data and Model Files Summary

This document describes the training data, model files, and test datasets preserved in version control.

## Trained Model ✅

**File**: `data/models/barplot_prediction.hdf5`
- **Size**: 14MB
- **Type**: Pre-trained neural network (ResNet/MobileNet architecture)
- **Purpose**: Identifies benchmark barplot charts in images
- **Status**: ✅ Committed to git
- **Usage**: Required for the application to run

## Test Datasets ✅

### Test Images
**Location**: `data/test_data/images/`
- **Size**: 796KB
- **Files**: 17 benchmark image samples (133981.JPEG - 133997.JPEG)
- **Purpose**: Validation dataset for barplot detection
- **Status**: ✅ Committed to git

### Test Video Frames
**Location**: `data/test_data/video_frames/`
- **Size**: 8.5MB
- **Files**: 159 video frame samples
- **Purpose**: Testing video frame barplot detection
- **Sampling**: Every 5 seconds from 0 to 870 seconds
- **Status**: ✅ Committed to git

### Test Audio Transcripts
**Location**: `data/test_data/audio/`
- **Size**: 24KB
- **Files**: 1 sample transcript (GM-G4UDIwqU.txt)
- **Purpose**: Audio transcription testing
- **Status**: ✅ Committed to git

## Model Performance Files ✅

**Location**: `data/model_performance/`

**Files**:
- `Eval_on_video_frames.xlsx` - Model evaluation metrics
- `Training loss by batch #.png` - Training loss visualization
- `Fine-tuning accuracy by batch #.png` - Fine-tuning accuracy chart
- `Validation loss by epoch #.png` - Validation loss visualization

**Status**: ✅ Committed to git

## Large Processing Results (Excluded) ⚠️

The following directories contain large temporary/output files and are **excluded from git** but **preserved on disk**:

### Testing Results Directory
**Location**: `testing/tmp/`
- **Size**: 1.0GB
- **Contents**: 
  - `video_results/` - Processed video benchmark data
  - `web_results_aws_collated/` - Scraped web benchmark data
  - `web_results_aws_collated.tar.gz` (58MB) - Archived results
- **Status**: ⚠️ On disk only (not in git)
- **Reason**: Too large for version control
- **Recommendation**: Back up separately or use Git LFS if needed

### Logs Directory
**Location**: `logs/`
- **Size**: 1.8MB
- **Contents**: Processing logs from previous runs
- **Status**: ⚠️ On disk only (not in git)

### Sample Output Files
**Location**: `testing/`
- **Files**:
  - `SearchResults_Web.xlsx` (10KB)
  - `SearchResults_YTVideos.xlsx` (10KB)
  - `Final_Results_Collated_Sorted.csv` (14KB)
  - `video_benchmark_metadata.xlsx` (9KB)
  - `web_benchmark_metadata.xlsx` (8KB)
- **Status**: ⚠️ On disk only (not in git)
- **Reason**: Generated output files excluded via .gitignore

## Training Data Location

The original training data used to fine-tune the ResNet/MobileNet models appears to have been:
- Benchmark images from tech review sites (test_images/)
- Video frames from YouTube reviews (test_video_frames2/)
- These were used to train the barplot detection model

The **trained model weights** (barplot_prediction.hdf5) are preserved, so you can:
- ✅ Run inference immediately
- ✅ Continue fine-tuning if needed
- ✅ Validate model performance

## What You Need to Do

### For Regular Use
**Nothing!** All necessary files are committed:
- ✅ Trained model
- ✅ Test datasets for validation
- ✅ Model performance metrics

### For Backing Up Large Results
If you want to preserve the 1GB of processing results:

1. **Option 1: External backup**
   ```bash
   tar -czf aibot-processing-results-backup.tar.gz testing/tmp/ logs/
   # Store externally (cloud storage, external drive, etc.)
   ```

2. **Option 2: Git LFS (for team collaboration)**
   ```bash
   # Install Git LFS
   git lfs install
   
   # Track large files
   git lfs track "testing/tmp/**"
   git lfs track "*.tar.gz"
   
   # Commit
   git add .gitattributes
   git add testing/tmp/
   git commit -m "Add large processing results via Git LFS"
   ```

3. **Option 3: Separate data repository**
   - Create a separate git repo just for large datasets
   - Keep code and data separate

## Verification

To verify all critical files are present:

```bash
# Check model file
ls -lh data/models/barplot_prediction.hdf5

# Check test datasets
du -sh data/test_data/images data/test_data/video_frames data/test_data/audio

# Check model performance files
ls -lh data/model_performance/*.xlsx data/model_performance/*.png

# Verify git tracking
git ls-files | grep -E "(hdf5|test_data|model_performance)"
```

## Summary

| Item | Size | In Git | On Disk | Notes |
|------|------|--------|---------|-------|
| Trained model | 14MB | ✅ | ✅ | Required for app |
| Test images | 796KB | ✅ | ✅ | Validation dataset |
| Test video frames | 8.5MB | ✅ | ✅ | Validation dataset |
| Test audio | 24KB | ✅ | ✅ | Sample transcript |
| Model performance | ~200KB | ✅ | ✅ | Training metrics |
| Processing results | 1.0GB | ❌ | ✅ | Excluded from git |
| Logs | 1.8MB | ❌ | ✅ | Runtime logs |

**Total in git**: ~23MB (reasonable for version control)
**Total on disk**: ~1.05GB (original data preserved)
