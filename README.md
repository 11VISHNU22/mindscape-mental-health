# 🧠 MindScape – Global Mental Health & Well-being Analytics

An interactive dashboard for analyzing global mental health data, providing insights into various mental health disorders across countries and over time.

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd MindScape
   ```

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

```bash
streamlit run app.py
```

The application will start and automatically open in your default web browser at `http://localhost:8501`.

## 🌐 Deployment on Streamlit Cloud

1. Push your code to a GitHub repository
2. Go to [Streamlit Cloud](https://share.streamlit.io/)
3. Click on "New app"
4. Connect your GitHub account and select the repository
5. Choose the branch and main file path (`app.py`)
6. Click "Deploy!"

## 📊 Features

- **Global Overview**: Interactive world map and top countries visualization
- **Disorder Trends**: Track mental health trends over time
- **Country Deep Dive**: Detailed analysis by country
- **Analytics**: Correlation and distribution analysis
- **Insights**: Data-driven insights and summaries

## 📂 Project Structure

```
MindScape/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── Mental health Depression disorder Data.csv  # Dataset
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Dataset: [Our World in Data](https://ourworldindata.org/mental-health)
- Streamlit for the amazing dashboard framework
- Plotly for interactive visualizations
