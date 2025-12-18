import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
from huggingface_hub import InferenceClient
import os

from utils import categorize_expenses, compare_with_budget, generate_recommendations
from utils_forecasting import prepare_monthly_data, forecast_next_month_expenses

# Initialize Hugging Face API key
HUGGINGFACE_API_KEY = os.getenv("HF_TOKEN")

# Function to format amount in INR
def format_inr(amount):
    return f"₹{amount:,.2f}"

# Function to get AI response
def get_ai_response(question, context=None):
    try:
        # Initialize the client with API key and zephyr-7b-beta model
        client = InferenceClient(
            "HuggingFaceH4/zephyr-7b-beta",
            token=HUGGINGFACE_API_KEY
        )
        
        # Prepare the prompt with context if available
        if context:
            prompt = f"""<|system|>
You are a helpful financial assistant. Provide clear, practical advice based on the user's financial context.
</s>
<|user|>
Context: {context}

Question: {question}
</s>
<|assistant|>"""
        else:
            prompt = f"""<|system|>
You are a helpful financial assistant. Provide clear, practical advice about personal finance and budgeting.
</s>
<|user|>
{question}
</s>
<|assistant|>"""
            
        # Get response from the model
        response = client.text_generation(
            prompt,
            max_new_tokens=256,
            temperature=0.7,
            repetition_penalty=1.2,
        )
        
        return response
        
    except Exception as e:
        return f"I apologize, but I encountered an error: {str(e)}. Please try again."

# Page configuration
st.set_page_config(
    page_title="MyBudgetAI | Smart Finance Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS with animations and modern styling
st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=swap');

    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes slideIn {
        from { transform: translateX(-30px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }

    @keyframes float {
        0% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(-8px) rotate(1deg); }
        100% { transform: translateY(0px) rotate(0deg); }
    }

    @keyframes glow {
        0% { box-shadow: 0 0 5px rgba(123, 97, 255, 0.2); }
        50% { box-shadow: 0 0 20px rgba(123, 97, 255, 0.4); }
        100% { box-shadow: 0 0 5px rgba(123, 97, 255, 0.2); }
    }

    /* Logo and Header */
    .logo-container {
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 2rem;
        position: relative;
        margin-bottom: 1rem;
    }

    .logo-text {
        font-family: 'Poppins', sans-serif;
        font-size: 3.8rem;
        font-weight: 800;
        color: #7B61FF;
        position: relative;
        padding: 1rem 2rem;
        display: flex;
        align-items: center;
        gap: 1rem;
        letter-spacing: -0.5px;
    }

    .money-icon {
        font-size: 3rem;
        color: #FFD700;
        padding: 0.5rem;
    }

    .logo-text::after {
        content: "AI";
        position: absolute;
        top: -10px;
        right: -10px;
        font-size: 1.4rem;
        font-weight: 700;
        color: #FF6B6B;
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        background-color: rgba(255, 107, 107, 0.1);
    }

    /* Cards with Animation */
    .metric-card {
        background: white;
        padding: 1.8rem;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        margin: 1rem;
        transition: transform 0.3s ease;
        animation: fadeIn 0.5s ease-out;
    }

    .metric-card:hover {
        transform: translateY(-5px);
        animation: glow 2s ease-in-out infinite;
    }

    /* Buttons with Animation */
    .stButton > button {
        background: linear-gradient(135deg, #7B61FF, #4DABF7);
        color: white;
        padding: 0.8rem 2rem;
        border-radius: 30px;
        border: none;
        font-weight: 600;
        transition: all 0.3s ease;
        animation: fadeIn 0.5s ease-out;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(123, 97, 255, 0.4);
    }

    /* File Uploader */
    .stFileUploader {
        padding: 2rem;
        animation: fadeIn 0.5s ease-out;
    }

    /* Insights Card with Animation */
    .insight-card {
        background: white;
        padding: 1.5rem;
        border-left: 5px solid #7B61FF;
        border-radius: 0 10px 10px 0;
        margin: 1rem 0;
        transition: transform 0.3s ease;
        animation: slideIn 0.5s ease-out;
    }

    .insight-card:hover {
        transform: translateX(5px);
    }

    /* Loading Animation */
    .stSpinner {
        animation: spin 1s linear infinite;
    }

    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }

    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
        padding: 0.5rem 0;
    }

    .stTabs [data-baseweb="tab"] {
        padding: 1rem 2rem;
        border-radius: 10px;
        background: white;
        transition: all 0.3s ease;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }

    .stTabs [data-baseweb="tab"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(123, 97, 255, 0.2);
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #7B61FF, #4DABF7);
        color: white !important;
        box-shadow: 0 5px 15px rgba(123, 97, 255, 0.3);
    }

    /* Tab Content Animation */
    .tab-content {
        animation: fadeIn 0.5s ease-out;
    }

    /* Chart Container Styling */
    .chart-container {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin: 1rem 0;
        transition: transform 0.3s ease;
    }

    .chart-container:hover {
        transform: translateY(-5px);
    }

    /* Sidebar Styling */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f8f9fa 0%, #ffffff 100%);
        padding: 1.5rem;
        border-radius: 0 20px 20px 0;
        box-shadow: 2px 0 10px rgba(0, 0, 0, 0.05);
    }

    .sidebar-section {
        background: white;
        padding: 1.2rem;
        border-radius: 15px;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
    }

    .sidebar-section:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        transform: translateX(5px);
    }

    .sidebar-section h2, .sidebar-section h3 {
        color: #2C3E50;
        margin-bottom: 1rem;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .sidebar-section h2 {
        font-size: 1.4rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #7B61FF;
    }

    .sidebar-section h3 {
        font-size: 1.2rem;
    }

    .category-input {
        margin-bottom: 1rem;
        padding: 0.8rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        transition: all 0.3s ease;
    }

    .category-input:hover {
        border-color: #7B61FF;
        box-shadow: 0 0 0 2px rgba(123, 97, 255, 0.1);
    }

    .category-input:focus {
        border-color: #7B61FF;
        box-shadow: 0 0 0 3px rgba(123, 97, 255, 0.2);
    }

    .divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, #7B61FF, transparent);
        margin: 1.5rem 0;
        opacity: 0.3;
    }

    .ai-assistant-section {
        background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
        padding: 1.2rem;
        border-radius: 15px;
        border: 1px solid rgba(123, 97, 255, 0.1);
    }

    .ai-input {
        width: 100%;
        padding: 0.8rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        transition: all 0.3s ease;
        margin-top: 0.5rem;
    }

    .ai-input:hover {
        border-color: #7B61FF;
        box-shadow: 0 0 0 2px rgba(123, 97, 255, 0.1);
    }

    .ai-input:focus {
        border-color: #7B61FF;
        box-shadow: 0 0 0 3px rgba(123, 97, 255, 0.2);
    }
    </style>
""", unsafe_allow_html=True)

# Enhanced Header with Logo
st.markdown("""
    <div class='logo-container'>
        <h1 class='logo-text'>
            <span class='money-icon'>💰</span>
            MyBudget
        </h1>
    </div>
""", unsafe_allow_html=True)

# Sidebar with better contrast
with st.sidebar:
    st.markdown("""
        <div class='sidebar-section'>
            <h2>📊 Budget Settings</h2>
        </div>
    """, unsafe_allow_html=True)
    
    categories = ["Food", "Transport", "Utilities", "Entertainment", "Shopping", "Health", "Other"]
    category_icons = {
        "Food": "🍽️", "Transport": "🚗", "Utilities": "💡",
        "Entertainment": "🎮", "Shopping": "🛍️", "Health": "⚕️", "Other": "📌"
    }
    
    budget_dict = {}
    for category in categories:
        st.markdown(f"""
            <div class='category-input'>
                <h3>{category_icons[category]} {category}</h3>
            </div>
        """, unsafe_allow_html=True)
        budget_dict[category] = st.number_input(
            f"Budget for {category}",
            min_value=0.0,
            step=1000.0,
            key=category,
            format="%0.2f",
            label_visibility="collapsed"
        )
    
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    st.markdown("""
        <div class='sidebar-section'>
            <h2>💰 Savings Goal</h2>
        </div>
    """, unsafe_allow_html=True)
    
    savings_goal = st.number_input(
        "Monthly Savings Target",
        min_value=0.0,
        step=1000.0,
        key="savings_goal",
        format="%0.2f",
        label_visibility="collapsed"
    )

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown("""
        <div class='ai-assistant-section'>
            <h2>💬 AI Financial Assistant</h2>
            <p style='color: #666; font-size: 0.9rem; margin-bottom: 0.5rem;'>
                Ask me anything about your finances...
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    user_question = st.text_input(
        "How can I help you with your finances?",
        placeholder="Type your question here...",
        label_visibility="collapsed"
    )
    
    if user_question:
        with st.spinner("Thinking... 🤔"):
            # Get context if data is uploaded
            if 'df' in locals():
                context = f"""
                Total Expenses: {format_inr(summary_df['Actual'].sum())}
                Total Budget: {format_inr(summary_df['Budget'].sum())}
                Categories over budget: {', '.join(overspent) if 'overspent' in locals() else 'None'}
                """
            else:
                context = None
                
            # Get AI response
            response = get_ai_response(user_question, context)
            
            # Display response in a nice format
            st.markdown("""
                <div style='background-color: white; padding: 1rem; border-radius: 10px; border-left: 4px solid #7B61FF;'>
                    <p style='color: #2C3E50; margin: 0;'>{}</p>
                </div>
            """.format(response), unsafe_allow_html=True)
            
            # Add a divider for multiple questions
            st.markdown("---")

# Main Content Area
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    uploaded_file = st.file_uploader(
        "Upload your CSV file",
        type=["csv"],
        accept_multiple_files=False,
        help="Upload your expense data in CSV format"
    )

if uploaded_file:
    st.markdown("""
        <div style='text-align: center; margin: 1rem 0; animation: fadeIn 0.5s ease-out;'>
            <span style='color: #28A745; font-size: 1.2rem;'>✓</span>
            <span>File uploaded successfully!</span>
        </div>
    """, unsafe_allow_html=True)
    
    with st.expander("Preview Your Data", expanded=False):
        df = pd.read_csv(uploaded_file)
        st.dataframe(df.head(), use_container_width=True)
    
    if st.button("🔍 Analyze My Expenses", type="primary"):
        # Step 1: Categorize
        categorized_df = categorize_expenses(df)
        
        # Step 2: Compare with budget
        summary_df, overspent = compare_with_budget(categorized_df, budget_dict)
        
        # Metrics Display with Better Contrast
        col1, col2, col3, col4 = st.columns(4)
        total_expenses = summary_df['Actual'].sum()
        total_budget = summary_df['Budget'].sum()
        actual_savings = total_budget - total_expenses
        
        metrics = [
            ("💰 Total Expenses", total_expenses),
            ("🎯 Total Budget", total_budget),
            ("💎 Current Savings", actual_savings),
            ("🎯 Savings Goal", savings_goal)
        ]
        
        for col, (label, value) in zip([col1, col2, col3, col4], metrics):
            with col:
                st.markdown(f"""
                    <div class='metric-card'>
                        <h3 style='color: #2C3E50; margin-bottom: 0.5rem;'>{label}</h3>
                        <h2 style='color: #7B61FF; margin: 0;'>{format_inr(value)}</h2>
                    </div>
                """, unsafe_allow_html=True)
        
        # Add Savings Progress Bar
        if savings_goal > 0:
            savings_percentage = min((actual_savings / savings_goal) * 100, 100)
            st.markdown(f"""
                <div style='margin-top: 1rem;'>
                    <h4 style='color: #2C3E50; margin-bottom: 0.5rem;'>Savings Progress</h4>
                    <div style='background-color: #f0f0f0; border-radius: 10px; height: 20px;'>
                        <div style='background-color: #7B61FF; width: {savings_percentage}%; height: 100%; border-radius: 10px;'></div>
                    </div>
                    <p style='text-align: right; color: #2C3E50; margin-top: 0.5rem;'>{savings_percentage:.1f}% of goal achieved</p>
                </div>
            """, unsafe_allow_html=True)
        
        # Tabs with Better Visibility
        tab1, tab2, tab3 = st.tabs(["📊 Summary", "📈 Distribution", "🔮 Forecast"])
        
        with tab1:
            st.markdown("### Expense Summary")
            st.markdown('<div class="tab-content">', unsafe_allow_html=True)
            display_summary = summary_df.copy()
            display_summary['Actual'] = display_summary['Actual'].apply(format_inr)
            display_summary['Budget'] = display_summary['Budget'].apply(format_inr)
            st.dataframe(
                display_summary,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Category": st.column_config.TextColumn(
                        "Category",
                        help="Expense category",
                        width="medium"
                    ),
                    "Actual": st.column_config.TextColumn(
                        "Actual",
                        help="Actual amount spent",
                        width="medium"
                    ),
                    "Budget": st.column_config.TextColumn(
                        "Budget",
                        help="Budgeted amount",
                        width="medium"
                    ),
                    "Difference": st.column_config.TextColumn(
                        "Difference",
                        help="Difference between actual and budget",
                        width="medium"
                    ),
                    "Status": st.column_config.TextColumn(
                        "Status",
                        help="Budget status",
                        width="medium"
                    )
                }
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with tab2:
            st.markdown("### Expenses Distribution")
            st.markdown('<div class="tab-content">', unsafe_allow_html=True)
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            fig = go.Figure(data=[go.Pie(
                labels=summary_df['Category'],
                values=summary_df['Actual'],
                hole=0.6,
                textinfo='label+percent',
                marker=dict(colors=px.colors.qualitative.Set3),
                hoverinfo='label+value+percent',
                hovertemplate="<b>%{label}</b><br>Amount: %{value:,.2f}<br>Percentage: %{percent}<extra></extra>",
                pull=[0.1 if i == summary_df['Actual'].idxmax() else 0 for i in range(len(summary_df))],
                rotation=45
            )])
            fig.update_layout(
                title="Expense Distribution by Category",
                annotations=[dict(
                    text=f"Total\n{format_inr(summary_df['Actual'].sum())}", 
                    x=0.5, y=0.5,
                    font_size=20,
                    showarrow=False
                )],
                hovermode='closest',
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                )
            )
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with tab3:
            st.markdown("### Next Month's Forecast")
            st.markdown('<div class="tab-content">', unsafe_allow_html=True)
            monthly_data = prepare_monthly_data(categorized_df)
            forecast_df = forecast_next_month_expenses(monthly_data)
            
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            # Bar chart for forecast
            fig = go.Figure(data=[go.Bar(
                x=forecast_df['Category'],
                y=forecast_df['Predicted_Next_Month'],
                marker_color='#7B61FF',
                text=[format_inr(x) for x in forecast_df['Predicted_Next_Month']],
                textposition='auto',
                hovertemplate="<b>%{x}</b><br>Forecast: %{y:,.2f}<extra></extra>"
            )])
            fig.update_layout(
                title="Predicted Expenses by Category",
                yaxis_title="Amount (₹)",
                xaxis_title="Category",
                plot_bgcolor='white',
                hovermode='x unified',
                showlegend=False,
                xaxis=dict(
                    tickangle=45
                )
            )
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Display forecast with better formatting
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            display_forecast = forecast_df.copy()
            display_forecast['Predicted_Next_Month'] = display_forecast['Predicted_Next_Month'].apply(format_inr)
            st.dataframe(
                display_forecast,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Category": st.column_config.TextColumn(
                        "Category",
                        help="Expense category",
                        width="medium"
                    ),
                    "Predicted_Next_Month": st.column_config.TextColumn(
                        "Next Month Forecast",
                        help="Predicted amount for next month",
                        width="medium"
                    )
                }
            )
            st.markdown('</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Insights with Better Visibility
        st.markdown("### 💡 Smart Insights")
        insights = generate_recommendations(summary_df)
        for insight in insights:
            st.markdown(f"""
                <div class='insight-card'>
                    {insight.replace("$", "₹")}
                </div>
            """, unsafe_allow_html=True)

else:
    # Welcome Screen with Better Contrast
    st.markdown("""
        <div class='metric-card' style='text-align: center; padding: 2.5rem;'>
            <h2 style='color: #2C3E50; margin-bottom: 1rem;'>Welcome to MyBudgetAI</h2>
            <p style='color: #666; font-size: 1.2rem; line-height: 1.6;'>
                Transform your finances with AI-powered insights
            </p>
        </div>
    """, unsafe_allow_html=True)