import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import io
import base64
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="College Placement Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and cache the placement data"""
    try:
        df = pd.read_csv('placement_data.csv')
        return df
    except FileNotFoundError:
        st.error("❌ Error: placement_data.csv file not found. Please ensure the file is in the same directory as app.py")
        st.stop()
    except Exception as e:
        st.error(f"❌ Error loading data: {str(e)}")
        st.stop()

def create_plotly_figure(fig):
    """Convert plotly figure to base64 for PDF"""
    img_bytes = fig.to_image(format="png", width=800, height=500)
    return img_bytes

def generate_pdf_report(df, filtered_df):
    """Generate PDF report with all charts"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    story = []
    styles = getSampleStyleSheet()
    
    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f77b4'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # Add title
    story.append(Paragraph("College Placement Analytics Report", title_style))
    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Summary statistics table
    story.append(Paragraph("Summary Statistics", styles['Heading2']))
    story.append(Spacer(1, 0.1*inch))
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Records', str(len(filtered_df))],
        ['Average Placement %', f"{filtered_df['placement_percentage'].mean():.2f}%"],
        ['Highest Package (LPA)', f"{filtered_df['highest_package_LPA'].max():.2f}"],
        ['Average Package (LPA)', f"{filtered_df['avg_package_LPA'].mean():.2f}"],
        ['Total Students', str(filtered_df['total_students'].sum())],
        ['Total Placed', str(filtered_df['placed_students'].sum())],
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(summary_table)
    story.append(PageBreak())
    
    # Note: In a real implementation, you would need to save plotly figures as images
    # and embed them. For now, we'll add a note about charts
    story.append(Paragraph("Note: Charts are available in the interactive dashboard.", styles['Normal']))
    story.append(Spacer(1, 0.2*inch))
    
    # Branch-wise comparison table
    story.append(Paragraph("Branch-wise Comparison", styles['Heading2']))
    story.append(Spacer(1, 0.1*inch))
    
    branch_summary = filtered_df.groupby('branch').agg({
        'placement_percentage': 'mean',
        'avg_package_LPA': 'mean',
        'total_students': 'sum',
        'placed_students': 'sum'
    }).round(2)
    branch_summary.reset_index(inplace=True)
    branch_summary.columns = ['Branch', 'Avg Placement %', 'Avg Package (LPA)', 'Total Students', 'Placed Students']
    
    # Convert to table format
    branch_data = [['Branch', 'Avg Placement %', 'Avg Package (LPA)', 'Total Students', 'Placed Students']]
    for _, row in branch_summary.iterrows():
        branch_data.append([
            row['Branch'],
            f"{row['Avg Placement %']:.2f}%",
            f"{row['Avg Package (LPA)']:.2f}",
            str(int(row['Total Students'])),
            str(int(row['Placed Students']))
        ])
    
    branch_table = Table(branch_data, colWidths=[1.5*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
    branch_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(branch_table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer

def main():
    # Header
    st.markdown('<h1 class="main-header">📊 College Placement Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    # Load data
    df = load_data()
    
    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    
    # Year filter
    years = sorted(df['year'].unique(), reverse=True)
    selected_years = st.sidebar.multiselect(
        "Select Years",
        options=years,
        default=years
    )
    
    # Branch filter
    branches = sorted(df['branch'].unique())
    selected_branches = st.sidebar.multiselect(
        "Select Branches",
        options=branches,
        default=branches
    )
    
    # Filter data
    filtered_df = df[
        (df['year'].isin(selected_years)) & 
        (df['branch'].isin(selected_branches))
    ]
    
    if filtered_df.empty:
        st.warning("⚠️ No data available for the selected filters. Please adjust your selection.")
        return
    
    # Key Metrics
    st.header("📈 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_students = filtered_df['total_students'].sum()
        st.metric("Total Students", f"{total_students:,}")
    
    with col2:
        total_placed = filtered_df['placed_students'].sum()
        st.metric("Total Placed", f"{total_placed:,}")
    
    with col3:
        avg_placement = filtered_df['placement_percentage'].mean()
        st.metric("Average Placement %", f"{avg_placement:.2f}%")
    
    with col4:
        avg_package = filtered_df['avg_package_LPA'].mean()
        st.metric("Average Package (LPA)", f"₹{avg_package:.2f}")
    
    st.divider()
    
    # Visualization Section
    st.header("📊 Visualizations")
    
    # Tabs for different visualizations
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Placement Trends", 
        "Salary Analysis", 
        "Company Analysis", 
        "Branch Comparison",
        "Internship Analysis"
    ])
    
    with tab1:
        st.subheader("Placement Percentage Trends")
        
        # Placement percentage over time by branch
        fig1 = px.line(
            filtered_df, 
            x='year', 
            y='placement_percentage', 
            color='branch',
            markers=True,
            title='Placement Percentage Trend by Branch',
            labels={'placement_percentage': 'Placement %', 'year': 'Year'}
        )
        fig1.update_layout(height=500, showlegend=True)
        st.plotly_chart(fig1, use_container_width=True)
        
        # Placement numbers over time
        col1, col2 = st.columns(2)
        
        with col1:
            placement_data = filtered_df.groupby('year').agg({
                'placed_students': 'sum',
                'unplaced_students': 'sum'
            }).reset_index()
            
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(
                x=placement_data['year'],
                y=placement_data['placed_students'],
                name='Placed',
                marker_color='#2ecc71'
            ))
            fig2.add_trace(go.Bar(
                x=placement_data['year'],
                y=placement_data['unplaced_students'],
                name='Unplaced',
                marker_color='#e74c3c'
            ))
            fig2.update_layout(
                title='Placed vs Unplaced Students Over Time',
                xaxis_title='Year',
                yaxis_title='Number of Students',
                barmode='stack',
                height=400
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        with col2:
            branch_placement = filtered_df.groupby('branch')['placement_percentage'].mean().sort_values(ascending=False)
            fig3 = px.bar(
                x=branch_placement.index,
                y=branch_placement.values,
                title='Average Placement % by Branch',
                labels={'x': 'Branch', 'y': 'Placement %'},
                color=branch_placement.values,
                color_continuous_scale='Blues'
            )
            fig3.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig3, use_container_width=True)
    
    with tab2:
        st.subheader("Salary Package Analysis")
        
        # Salary trends over time
        fig4 = px.line(
            filtered_df,
            x='year',
            y=['highest_package_LPA', 'avg_package_LPA', 'median_package_LPA', 'lowest_package_LPA'],
            color='branch',
            title='Salary Package Trends by Branch',
            labels={'value': 'Package (LPA)', 'year': 'Year'}
        )
        fig4.update_layout(height=500)
        st.plotly_chart(fig4, use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Average package by branch
            branch_salary = filtered_df.groupby('branch')['avg_package_LPA'].mean().sort_values(ascending=False)
            fig5 = px.bar(
                x=branch_salary.index,
                y=branch_salary.values,
                title='Average Package by Branch',
                labels={'x': 'Branch', 'y': 'Average Package (LPA)'},
                color=branch_salary.values,
                color_continuous_scale='Greens'
            )
            fig5.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig5, use_container_width=True)
        
        with col2:
            # Package range comparison
            package_comparison = filtered_df.groupby('branch').agg({
                'highest_package_LPA': 'max',
                'lowest_package_LPA': 'min',
                'avg_package_LPA': 'mean'
            }).reset_index()
            
            fig6 = go.Figure()
            fig6.add_trace(go.Bar(
                name='Highest',
                x=package_comparison['branch'],
                y=package_comparison['highest_package_LPA'],
                marker_color='#3498db'
            ))
            fig6.add_trace(go.Bar(
                name='Average',
                x=package_comparison['branch'],
                y=package_comparison['avg_package_LPA'],
                marker_color='#2ecc71'
            ))
            fig6.add_trace(go.Bar(
                name='Lowest',
                x=package_comparison['branch'],
                y=package_comparison['lowest_package_LPA'],
                marker_color='#e74c3c'
            ))
            fig6.update_layout(
                title='Package Range Comparison by Branch',
                xaxis_title='Branch',
                yaxis_title='Package (LPA)',
                barmode='group',
                height=400
            )
            st.plotly_chart(fig6, use_container_width=True)
    
    with tab3:
        st.subheader("Top Companies Analysis")
        
        # Collect all companies and their student counts
        companies_data = []
        for _, row in filtered_df.iterrows():
            companies_data.append({'company': row['top_company_1'], 'students': row['top_company_1_students'], 'branch': row['branch']})
            companies_data.append({'company': row['top_company_2'], 'students': row['top_company_2_students'], 'branch': row['branch']})
            companies_data.append({'company': row['top_company_3'], 'students': row['top_company_3_students'], 'branch': row['branch']})
        
        companies_df = pd.DataFrame(companies_data)
        company_totals = companies_df.groupby('company')['students'].sum().sort_values(ascending=False).head(15)
        
        fig7 = px.bar(
            x=company_totals.values,
            y=company_totals.index,
            orientation='h',
            title='Top 15 Companies by Total Hires',
            labels={'x': 'Number of Students', 'y': 'Company'},
            color=company_totals.values,
            color_continuous_scale='Viridis'
        )
        fig7.update_layout(height=500, showlegend=False)
        st.plotly_chart(fig7, use_container_width=True)
        
        # Company distribution by branch
        company_branch = companies_df.groupby(['company', 'branch'])['students'].sum().reset_index()
        top_companies = company_totals.head(10).index.tolist()
        company_branch_filtered = company_branch[company_branch['company'].isin(top_companies)]
        
        fig8 = px.bar(
            company_branch_filtered,
            x='company',
            y='students',
            color='branch',
            title='Top 10 Companies - Distribution by Branch',
            labels={'students': 'Number of Students', 'company': 'Company'},
            barmode='stack'
        )
        fig8.update_layout(height=400, xaxis_tickangle=-45)
        st.plotly_chart(fig8, use_container_width=True)
    
    with tab4:
        st.subheader("Branch-wise Comprehensive Comparison")
        
        # Branch comparison metrics
        branch_metrics = filtered_df.groupby('branch').agg({
            'placement_percentage': 'mean',
            'avg_package_LPA': 'mean',
            'total_students': 'sum',
            'placed_students': 'sum',
            'internship_conversion_rate_percent': 'mean'
        }).round(2)
        branch_metrics.columns = ['Avg Placement %', 'Avg Package (LPA)', 'Total Students', 'Placed Students', 'Avg Internship Conversion %']
        branch_metrics = branch_metrics.sort_values('Avg Placement %', ascending=False)
        
        st.dataframe(branch_metrics, use_container_width=True)
        
        # Heatmap of branch performance
        fig9 = px.imshow(
            branch_metrics.T,
            labels=dict(x="Branch", y="Metric", color="Value"),
            title="Branch Performance Heatmap",
            aspect="auto",
            color_continuous_scale='RdYlGn'
        )
        fig9.update_layout(height=400)
        st.plotly_chart(fig9, use_container_width=True)
        
        # Multi-metric comparison
        fig10 = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Placement %', 'Average Package', 'Total Students', 'Internship Conversion %'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        branch_metrics_sorted = branch_metrics.sort_values('Avg Placement %', ascending=True)
        
        fig10.add_trace(
            go.Bar(x=branch_metrics_sorted.index, y=branch_metrics_sorted['Avg Placement %'], name='Placement %'),
            row=1, col=1
        )
        fig10.add_trace(
            go.Bar(x=branch_metrics_sorted.index, y=branch_metrics_sorted['Avg Package (LPA)'], name='Package'),
            row=1, col=2
        )
        fig10.add_trace(
            go.Bar(x=branch_metrics_sorted.index, y=branch_metrics_sorted['Total Students'], name='Students'),
            row=2, col=1
        )
        fig10.add_trace(
            go.Bar(x=branch_metrics_sorted.index, y=branch_metrics_sorted['Avg Internship Conversion %'], name='Conversion %'),
            row=2, col=2
        )
        
        fig10.update_layout(height=600, showlegend=False, title_text="Branch Performance Dashboard")
        st.plotly_chart(fig10, use_container_width=True)
    
    with tab5:
        st.subheader("Internship Conversion Analysis")
        
        # Internship conversion rate trends
        fig11 = px.line(
            filtered_df,
            x='year',
            y='internship_conversion_rate_percent',
            color='branch',
            markers=True,
            title='Internship Conversion Rate Trends',
            labels={'internship_conversion_rate_percent': 'Conversion Rate %', 'year': 'Year'}
        )
        fig11.update_layout(height=500)
        st.plotly_chart(fig11, use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            branch_conversion = filtered_df.groupby('branch')['internship_conversion_rate_percent'].mean().sort_values(ascending=False)
            fig12 = px.bar(
                x=branch_conversion.index,
                y=branch_conversion.values,
                title='Average Internship Conversion Rate by Branch',
                labels={'x': 'Branch', 'y': 'Conversion Rate %'},
                color=branch_conversion.values,
                color_continuous_scale='Purples'
            )
            fig12.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig12, use_container_width=True)
        
        with col2:
            # Relationship between conversion rate and placement %
            fig13 = px.scatter(
                filtered_df,
                x='internship_conversion_rate_percent',
                y='placement_percentage',
                color='branch',
                size='total_students',
                title='Internship Conversion vs Placement %',
                labels={
                    'internship_conversion_rate_percent': 'Internship Conversion Rate %',
                    'placement_percentage': 'Placement %'
                },
                hover_data=['year']
            )
            fig13.update_layout(height=400)
            st.plotly_chart(fig13, use_container_width=True)
    
    st.divider()
    
    # Data Table
    st.header("📋 Detailed Data Table")
    st.dataframe(filtered_df, use_container_width=True, height=400)
    
    # Download Section
    st.divider()
    st.header("💾 Export Data")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # CSV Download
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Filtered Data as CSV",
            data=csv,
            file_name=f"placement_data_filtered_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    with col2:
        # PDF Report
        if st.button("📄 Generate PDF Report"):
            try:
                pdf_buffer = generate_pdf_report(df, filtered_df)
                st.download_button(
                    label="📥 Download PDF Report",
                    data=pdf_buffer,
                    file_name=f"placement_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf"
                )
            except Exception as e:
                st.error(f"Error generating PDF: {str(e)}")

if __name__ == "__main__":
    main()

