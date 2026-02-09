# WASSCE Auto-Analysis System - PDF Auto-Extractor

An intelligent Python system that **automatically extracts** student data from WASSCE results PDFs and generates comprehensive analysis reports. **Use the same code every year** - just upload a new PDF!

## 🎯 Key Features

- **✨ Automatic PDF Extraction**: No manual data entry required
- **📊 Comprehensive Analysis**: Grade distributions, pass rates, aggregates
- **📄 Professional PDF Reports**: Ready-to-print analysis documents
- **🔄 Reusable Every Year**: Same code works with any year's results
- **✅ Data Validation**: Automatically checks for issues
- **📝 JSON Export**: Raw data for further analysis

## 🚀 Quick Start

### Installation

```bash
# Install required libraries
pip install pdfplumber reportlab --break-system-packages
```

### Basic Usage

```bash
# Method 1: Run with PDF path as argument
python wassce_auto_analysis.py "path/to/your/results.pdf"

# Method 2: Run with default path (edit script to set default)
python wassce_auto_analysis.py
```

### Example

```bash
python wassce_auto_analysis.py "LOUIS_RUTTEN_SHS_RESULTS_LISTING_2025.pdf"
```

## 📋 How It Works

### Step 1: PDF Data Extraction
The system automatically:
- Reads the PDF file page by page
- Extracts student index numbers, names, and results
- Identifies subjects and grades using pattern matching
- Captures school metadata (name, code, year)

### Step 2: Data Validation
Checks for:
- Students with missing results
- Inconsistent subject counts
- Invalid grades
- Lists all unique subjects found

### Step 3: Statistical Analysis
Calculates:
- Grade distribution per subject (A1-F9)
- Pass rates (A1-C6 and A1-E8)
- Best 6 aggregate scores
- Students passing all 8 subjects

### Step 4: Report Generation
Creates:
- Professional PDF report
- JSON file with raw data
- Automatically named based on year and school

## 📤 Output Files

### PDF Report
**Filename**: `WASSCE_2025_Analysis_0100112.pdf`

Contains:
1. School name and year header
2. Subject-by-subject grade distribution table
3. Pass rate percentages
4. Summary statistics
5. Aggregate score distribution

### JSON Data File
**Filename**: `WASSCE_2025_Data_0100112.json`

Contains:
```json
{
  "metadata": {
    "school_name": "LOUIS RUTTEN SHS",
    "school_number": "0100112",
    "year": "2025",
    "total_candidates": 44
  },
  "students": [...],
  "analysis": {...}
}
```

## 🎓 Example Output

```
================================================================================
WASSCE RESULTS ANALYSIS SYSTEM - PDF AUTO-EXTRACTOR
================================================================================

[1/4] Extracting student data from PDF...
Total pages: 11

✓ Extraction complete!
  School: LOUIS RUTTEN SHS
  Year: 2025
  Candidates: 44
  Subjects found: 17

[2/4] Validating extracted data...

=== Data Validation ===
✓ Average subjects per student: 8.0

✓ Unique subjects found (17):
  - BIOLOGY: 25 students
  - CHEMISTRY: 25 students
  - CHRISTIAN REL STUD: 6 students
  - ECONOMICS: 12 students
  - ENGLISH LANG: 44 students
  - FOODS & NUTRITION: 5 students
  - FRENCH: 8 students
  - GEOGRAPHY: 9 students
  - GOVERNMENT: 9 students
  - HISTORY: 6 students
  - INTEGRATED SCIENCE: 44 students
  - LIT-IN-ENGLISH: 6 students
  - MATHEMATICS(CORE): 44 students
  - MATHEMATICS(ELECT): 28 students
  - MGT IN LIVING: 5 students
  - PHYSICS: 25 students
  - SOCIAL STUDIES: 44 students

✓ Data validation complete!

[3/4] Analyzing results...
      ✓ Analysis complete
      - Total candidates: 44
      - Students with 8 passes: 34
      - A1-E8 pass rate: 96.9%
      - A1-C6 pass rate: 84.9%

[4/4] Generating PDF report...

✓ PDF created successfully: WASSCE_2025_Analysis_0100112.pdf

================================================================================
ANALYSIS COMPLETE!
================================================================================

PDF Report: WASSCE_2025_Analysis_0100112.pdf
JSON Data: WASSCE_2025_Data_0100112.json

✅ Success! Your analysis report is ready.
```

## 🔧 Advanced Usage

### Custom Output Location

```python
# Edit the main() function
output_file = f"/custom/path/WASSCE_{year}_Analysis.pdf"
pdf_file = create_analysis_pdf(analysis, metadata, output_file)
```

### Process Multiple Years

```python
# Process multiple PDF files
pdf_files = [
    "WASSCE_2023_Results.pdf",
    "WASSCE_2024_Results.pdf",
    "WASSCE_2025_Results.pdf"
]

for pdf_path in pdf_files:
    analysis, pdf_file = main(pdf_path)
```

### Extract Data Only (No PDF Report)

```python
# Just extract and validate
students_data, metadata = extract_student_data_from_pdf("results.pdf")
validate_student_data(students_data)

# Save as JSON
import json
with open('extracted_data.json', 'w') as f:
    json.dump(students_data, f, indent=2)
```

## 📊 Understanding the Extraction

### Subject Name Mapping
The system automatically standardizes subject names:

```python
"MATHEMATICS CORE" → "MATHEMATICS(CORE)"
"ENGLISH LANGUAGE" → "ENGLISH LANG"
"CHRISTIAN RELIGIOUS STUDIES" → "CHRISTIAN REL STUD"
"LITERATURE IN ENGLISH" → "LIT-IN-ENGLISH"
# ... and more
```

### Pattern Recognition
Extracts data using:
- **Index Numbers**: 10-digit patterns (e.g., 0100112001)
- **Grades**: A1-E8, F9 patterns
- **Subjects**: UPPERCASE text before " - " grade separator

## ⚠️ Troubleshooting

### PDF Not Recognized

**Problem**: "No student data extracted"

**Solutions**:
1. Ensure PDF is text-based (not scanned image)
2. Check PDF format matches WAEC standard format
3. Try opening PDF manually to verify readability

### Missing Students

**Problem**: Fewer students extracted than expected

**Solutions**:
1. Check the validation report for warnings
2. Look at `WASSCE_YEAR_Data_SCHOOL.json` to see what was extracted
3. PDF may have formatting inconsistencies

### Wrong Subject Names

**Problem**: Subjects appear with unusual names

**Solutions**:
1. Add mapping in the `subject_mapping` dictionary:
```python
subject_mapping = {
    'YOUR VARIATION': 'STANDARD NAME',
    # Add more mappings
}
```

### Extraction Errors

**Problem**: Script crashes during extraction

**Solutions**:
```bash
# Check pdfplumber installation
pip install --upgrade pdfplumber --break-system-packages

# Try with a different PDF reader
pip install PyPDF2 --break-system-packages
```

## 🔍 Data Validation Checks

The system automatically checks for:

1. **Empty Results**: Students with no grades
2. **Subject Count**: Average and outliers
3. **Grade Validity**: Only A1-F9 accepted
4. **Subject Coverage**: Shows which subjects were found

## 📈 Customization Options

### Change Aggregate Ranges

```python
aggregate_distribution = {
    '6-8': 0,      # Excellent
    '9-12': 0,     # Very Good
    '13-18': 0,    # Good
    '19-24': 0,    # Average
    '25+': 0       # Below Average
}
```

### Modify Pass Criteria

```python
# For A1-C6 passes (Credit and above)
specific_pass = sum(grades[g] for g in ['A1', 'B2', 'B3', 'C4', 'C5', 'C6'])

# For A1-D7 passes (if you want to include D7)
general_pass = sum(grades[g] for g in ['A1', 'B2', 'B3', 'C4', 'C5', 'C6', 'D7'])
```

### Add School Logo

```python
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image

# Add to create_analysis_pdf function
logo = Image('school_logo.png', width=1*inch, height=1*inch)
story.insert(0, logo)
```

## 💾 Working with Extracted Data

### Load JSON Data

```python
import json

# Load the extracted data
with open('WASSCE_2025_Data_0100112.json', 'r') as f:
    data = json.load(f)

# Access different sections
students = data['students']
metadata = data['metadata']
analysis = data['analysis']

# Find specific student
student = next(s for s in students if s['index'] == '0100112001')
print(student['results'])
```

### Export to Excel

```python
import pandas as pd

# Convert students data to DataFrame
df = pd.DataFrame(students)

# Expand results dictionary into columns
results_df = pd.json_normalize(students, sep='_')

# Save to Excel
results_df.to_excel('WASSCE_2025_Results.xlsx', index=False)
```

### Compare Multiple Years

```python
# Load multiple years
import json

years = ['2023', '2024', '2025']
all_data = {}

for year in years:
    with open(f'WASSCE_{year}_Data_0100112.json', 'r') as f:
        all_data[year] = json.load(f)

# Compare pass rates
for year, data in all_data.items():
    print(f"{year}: {data['analysis']['a1_c6_percentage']:.1f}%")
```

## 🎯 Best Practices

### Annual Workflow

1. **Download** WASSCE results PDF from WAEC portal
2. **Save** with consistent naming (e.g., `SCHOOL_WASSCE_2025.pdf`)
3. **Run** analysis: `python wassce_auto_analysis.py SCHOOL_WASSCE_2025.pdf`
4. **Review** validation output for any issues
5. **Check** PDF report for accuracy
6. **Archive** both PDF report and JSON data
7. **Compare** with previous years if needed

### File Organization

```
/WASSCE_Analysis/
├── wassce_auto_analysis.py
├── Raw_PDFs/
│   ├── WASSCE_2023.pdf
│   ├── WASSCE_2024.pdf
│   └── WASSCE_2025.pdf
├── Reports/
│   ├── WASSCE_2023_Analysis.pdf
│   ├── WASSCE_2024_Analysis.pdf
│   └── WASSCE_2025_Analysis.pdf
└── Data/
    ├── WASSCE_2023_Data.json
    ├── WASSCE_2024_Data.json
    └── WASSCE_2025_Data.json
```

## 📞 Support

### Common Questions

**Q: Can I use this for other exam boards?**
A: Yes, but you may need to adjust the extraction patterns to match the format.

**Q: What if student names have special characters?**
A: The script handles most Unicode characters automatically.

**Q: Can I analyze multiple schools at once?**
A: Yes, process each school's PDF separately, then combine the JSON data.

**Q: How accurate is the extraction?**
A: Very accurate for standard WAEC PDFs. Always verify the validation report.

## 🔄 Version History

- **v2.0** (Current): Automatic PDF extraction, no manual data entry
- **v1.0**: Manual data entry required

## 📝 License

This code is provided as-is for educational and administrative purposes.

---

**Created for**: LOUIS RUTTEN SENIOR HIGH SCHOOL, WA  
**System**: WASSCE Results Analysis - Auto-Extractor  
**Year**: 2025 and beyond 🚀
