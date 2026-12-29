# Crime Intelligence & Hotspot Unit

An interactive Streamlit dashboard for exploring crime trends, geospatial heatmaps, and hotspot clusters across India using **Plotly** and **Folium**.

> **Disclaimer:** This project uses a **synthetic dataset** (`india_crime_synthetic_3000.csv`) created strictly for educational, analytical, and demonstration purposes. It does not represent real-world crime statistics.

---

## Features

- **Interactive Dashboard (`app.py`)**: Filter and analyze crime patterns using a clean Streamlit interface.
- **Geospatial Heatmaps (`crime_heatmap.html`)**: Visualize crime density across locations.
- **Hotspot Mapping (`hotspot_map.html`)**: Identify concentrated hotspot areas with interactive Folium maps.
- **Dynamic Charts**: Interactive visualizations built with Plotly for quick trend analysis.

---

## Project Structure

```text
crime-intelligence-hotspot-unit/
├── app.py                          # Main Streamlit dashboard application
├── india_crime_synthetic_3000.csv  # Synthetic dataset (3,000 records)
├── crime_heatmap.html              # Exported standalone Folium heatmap
├── hotspot_map.html                # Exported standalone hotspot map
├── requirements.txt                # Python dependencies
├── .gitignore                      # Git ignore rules
└── README.md                       # Project documentation
```

---

## Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/crime-intelligence-hotspot-unit.git
   cd crime-intelligence-hotspot-unit
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Streamlit app**
   ```bash
   streamlit run app.py
   ```

---

## Dependencies

- `streamlit`
- `pandas`
- `plotly`
- `folium`

---

## Deployment

You can deploy this dashboard directly on **Streamlit Community Cloud**:
1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io/).
3. Select this repository and set `app.py` as the main file path.
4. Click **Deploy**.