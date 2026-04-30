#import required libraries
import streamlit as st
from streamlit_option_menu import option_menu
import pandas as pd
import os
import json

#import custom modules
from src.data_processor import DataProcessor
from src.anomaly_detector import AnomalyDetector
from src.llm_engine import LLMEngine
from src.config import RAW_DATA_PATH

#configure the streamlit page
st.set_page_config(page_title="hr analytics assistant", layout="wide")

st.title("hr analytics assistant (seshat-style)")

#horizontal option menu for navigation
selected = option_menu(
    menu_title=None,
    options=["eda", "anomalies", "ai insights"],
    default_index=0,
    orientation="horizontal"
)

#helper function to load and process data
@st.cache_data
def load_data():
    if not os.path.exists(RAW_DATA_PATH):
        return None
    processor = DataProcessor(RAW_DATA_PATH)
    df = processor.load_and_clean_data()
    
    if df is None:
        return None
        
    processor.engineer_features()
    metrics = processor.get_basic_metrics()
    processor.generate_eda_charts("data/processed/")
    return processor.cleaned_df, metrics

df_cleaned, basic_metrics = load_data() or (None, None)

if df_cleaned is None:
    st.warning("raw dataset not found. please run scripts/generate_hr_data.py first.")
    st.stop()

#exploratory data analysis
if selected == "eda":
    st.header("data processing & exploratory analysis")
    
    st.subheader("key metrics")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("total employees", basic_metrics.get("total_employees", 0))
    col2.metric("avg monthly income", f"${basic_metrics.get('avg_monthly_income', 0)}")
    col3.metric("avg attendance", f"{basic_metrics.get('avg_attendance_pct', 0)}%")
    col4.metric("attrition rate", f"{basic_metrics.get('attrition_rate_pct', 0)}%")

    st.subheader("exploratory charts")
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        if os.path.exists("data/processed/attrition_dist.png"):
            st.image("data/processed/attrition_dist.png")
            
    with chart_col2:
        if os.path.exists("data/processed/dept_attrition.png"):
            st.image("data/processed/dept_attrition.png")
            
    st.subheader("cleaned dataset preview")
    st.dataframe(df_cleaned.head(10))


#anomaly detection
elif selected == "anomalies":
    st.header("ai insights & anomaly detection")
    
    #initialize detector and run
    detector = AnomalyDetector(df_cleaned)
    anomalies = detector.run_detection()
    insights = detector.generate_basic_insights()
    
    if not insights:
        st.success("no significant anomalies detected in the current dataset.")
    else:
        st.subheader("detected anomalies")
        for idx, item in enumerate(insights):
            #set color based on risk
            risk_color = "red" if item["risk"] == "High" else "orange"
            st.markdown(f"**insight {idx + 1}:** {item['insight']}")
            st.markdown(f"**risk level:** :{risk_color}[{item['risk']}]")
            st.divider()
            
        st.subheader("raw anomaly data (json format)")
        st.json(anomalies)


#explainability & final report
elif selected == "ai insights":
    st.header("explainability & summary report")
    
    #initialize llm engine and anomaly detector
    llm = LLMEngine()
    detector = AnomalyDetector(df_cleaned)
    detector.run_detection()
    insights = detector.generate_basic_insights()
    
    #model selection widget
    st.subheader("model selection")
    selected_model = st.radio(
        "choose the ai provider for analysis:",
        options=["ollama (local gemma 2b)", "groq api (llama 3.1 8b instant)"],
        horizontal=True
    )
    
    #update the llm engine provider based on user selection
    if "ollama" in selected_model:
        llm.provider = "ollama"
    else:
        llm.provider = "groq"
        
    st.info(f"currently active model: {selected_model}")
    
    tab1, tab2 = st.tabs(["ask the ai (explain anomaly)", "generate full report"])
    
    with tab1:
        st.subheader("explain a specific finding")
        if insights:
            #let user select an anomaly to explain
            options = [item["insight"] for item in insights]
            selected_anomaly = st.selectbox("select an anomaly to explain:", options)
            
            if st.button("explain this"):
                with st.spinner("generating explanation..."):
                    explanation = llm.explain_anomaly(selected_anomaly)
                    st.write(explanation)
        else:
            st.write("no anomalies found to explain.")
            
    with tab2:
        st.subheader("executive summary report")
        if st.button("generate full report"):
            if not insights:
                st.warning("no insights available to generate a report.")
            else:
                with st.spinner("compiling report... this may take a moment."):
                    report = llm.generate_summary_report(insights)
                    st.markdown(report)
                    
                    #allow downloading the report
                    st.download_button(
                        label="download report as text",
                        data=report,
                        file_name="hr_summary_report.txt",
                        mime="text/plain"
                    )