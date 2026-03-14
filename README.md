# College Placement Analytics Dashboard

A comprehensive Streamlit-based analytics dashboard for analyzing college placement data with interactive visualizations and PDF report generation.

## Features

- 📊 **Interactive Visualizations**: Multiple charts and graphs using Plotly
- 🔍 **Advanced Filtering**: Filter data by year and branch
- 📈 **Key Metrics**: Quick overview of important statistics
- 📋 **Detailed Analysis**: 
  - Placement trends over time
  - Salary package analysis
  - Company hiring patterns
  - Branch-wise comparisons
  - Internship conversion rates
- 💾 **Data Export**: Download filtered data as CSV
- 📄 **PDF Reports**: Generate comprehensive PDF reports with statistics

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Installation

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Place your CSV file**:
   - Ensure `placement_data.csv` is in the same directory as `app.py`
   - The CSV should have the following columns:
     - year, branch, total_students, placed_students, unplaced_students
     - placement_percentage, highest_package_LPA, median_package_LPA
     - lowest_package_LPA, avg_package_LPA
     - top_company_1, top_company_1_students, top_company_2, top_company_2_students
     - top_company_3, top_company_3_students
     - top_job_role_1, top_job_role_2, top_job_role_3
     - internship_conversion_rate_percent

## Usage

1. **Run the Streamlit app**:
   ```bash
   streamlit run app.py
   ```

2. **Access the dashboard**:
   - The app will automatically open in your default web browser
   - If not, navigate to `http://localhost:8501`

3. **Use the dashboard**:
   - Use the sidebar filters to select specific years and branches
   - Explore different tabs for various analyses
   - View detailed data in the data table
   - Export data as CSV or generate PDF reports

## Dashboard Sections

### 1. Key Metrics
Quick overview of:
- Total students
- Total placed students
- Average placement percentage
- Average salary package

### 2. Placement Trends
- Placement percentage trends over time by branch
- Placed vs unplaced students comparison
- Average placement percentage by branch

### 3. Salary Analysis
- Salary package trends (highest, average, median, lowest)
- Average package comparison by branch
- Package range visualization

### 4. Company Analysis
- Top companies by total hires
- Company distribution across branches

### 5. Branch Comparison
- Comprehensive branch-wise metrics
- Performance heatmap
- Multi-metric comparison dashboard

### 6. Internship Analysis
- Internship conversion rate trends
- Conversion rate by branch
- Relationship between conversion rate and placement percentage

## File Structure

```
placement_analytic_dashboard/
│
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── placement_data.csv     # Your placement data (add manually)
```

## Troubleshooting

### File Not Found Error
- Ensure `placement_data.csv` is in the same directory as `app.py`
- Check that the filename is exactly `placement_data.csv` (case-sensitive)

### Import Errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Verify Python version is 3.8 or higher: `python --version`

### Chart Display Issues
- Clear browser cache and refresh the page
- Check browser console for any JavaScript errors

### PDF Generation Issues
- Ensure ReportLab is properly installed
- Check that you have write permissions in the directory

## Technologies Used

- **Streamlit**: Web application framework
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive visualizations
- **ReportLab**: PDF generation

## License

This project is open source and available for educational purposes.

## Support

For issues or questions, please check:
1. Ensure all dependencies are installed correctly
2. Verify the CSV file format matches the expected structure
3. Check that Python version is 3.8 or higher

---

**Note**: Make sure to add your `placement_data.csv` file to the project directory before running the application.

