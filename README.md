# HR Analytics Assistant (Seshat-style)

An AI-powered data analytics tool designed to transform raw HR datasets into actionable insights. This assistant identifies trends, detects statistical anomalies (like sudden attrition spikes), and provides human-readable explanations using LLMs (Groq or local Ollama).

## Features
*   **EDA & Processing** - Automated cleaning and exploratory data analysis.
*   **Anomaly Detection** - Statistical outlier detection using Z-scores.
*   **AI Insights** - Natural language explanations and executive summary reports.
*   **Model Switching** - Toggle between high-speed cloud inference (Groq/Llama 3.1) and local private inference (Ollama/Gemma 2b).
*   **Interactive UI** - Clean, tabbed interface built with Streamlit.

## Architecture

```mermaid
graph TD
    A[HR Raw Data .csv] --> B[Data Processor]
    B --> C[Cleaned Dataset]
    C --> D[Anomaly Detector]
    D --> E[Insights Logic]
    
    E --> F[Streamlit Interface]
    
    F --> G{LLM Engine}
    G -->|Cloud| H[Groq API - Llama 3.1]
    G -->|Local| I[Ollama - Gemma 2b]
    
    H --> J[Human Readable Report]
    I --> J
```

## Live Demo
![Project Demo](./live_demo.gif)

## Tech Stack
*   **Frontend:** Streamlit, Streamlit Option Menu
*   **Analysis:** Pandas, NumPy, Scipy, Matplotlib, Seaborn
*   **AI/LLM:** Groq API (Llama 3.1 8b), Ollama (Gemma 2b)
*   **Environment:** Python-dotenv

## Installation & Setup

1. **Clone the Repository**
   ```powershell
   git clone https://github.com/raghavendranhp/hr_analytics_assistant.git
   cd hr_analytics_assistant
   ```

2. **Install Dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**
   Create a `.env` file in the root directory:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ACTIVE_PROVIDER=ollama
   OLLAMA_BASE_URL=http://localhost:11434
   ```

4. **Generate Sample Data**
   ```powershell
   python scripts/generate_hr_data.py
   ```

5. **Run the Application**
   ```powershell
   streamlit run app.py
   ```

## Folder Structure
```text
hr_analytics_assistant/
|-- app.py                  # Main Streamlit application
|-- scripts/
|   |-- generate_hr_data.py # Synthetic data generator
|-- src/
|   |-- data_processor.py   # Cleaning & EDA logic
|   |-- anomaly_detector.py # Statistical outlier logic
|   |-- llm_engine.py       # Groq/Ollama integration
|   |-- config.py           # Configuration & Env management
|-- prompts/
|   |-- system_prompt.txt   # AI Persona definition
|-- data/                   # Raw and processed CSVs/Charts
```


