# Airbnb Data Analysis & Interactive Dashboard

## 1. Project Overview

The **Airbnb Data Analysis & Interactive Dashboard** project focuses on analysing Airbnb listing data to understand property distribution, pricing patterns, host performance, customer preferences, and availability trends.

The project uses Python for data analysis and Streamlit to build an interactive dashboard. Users can explore the dataset through filters, visualisations, key performance indicators (KPIs), and detailed data tables.

The main objective is to transform raw Airbnb data into meaningful insights that help users understand the short-term rental market and make data-driven decisions.

## 2. Project Objectives

- Analyse Airbnb listings across different neighbourhoods and locations.
- Identify areas with the highest number of listings.
- Understand pricing patterns across different neighbourhoods and room types.
- Analyse host performance, including verified hosts and hosts with multiple listings.
- Explore customer preferences based on room types and reviews.
- Examine availability and booking-related trends.
- Build an interactive dashboard for easy data exploration.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| Matplotlib | Data visualisation |
| Seaborn | Statistical visualisation |
| Plotly | Interactive charts and graphs |
| Streamlit | Interactive web dashboard |
| Jupyter Notebook | Data analysis and exploration |
| Git & GitHub | Version control and project hosting |

## 4. Dataset Information

**Dataset:** Airbnb Open Data

The dataset contains information about Airbnb listings, including property details, host information, pricing, reviews, room types, neighbourhoods, and availability.

Important columns include:

- `id` – Unique listing identifier
- `name` – Property or listing name
- `host_id` – Unique host identifier
- `host_identity_verified` – Host verification status
- `neighbourhood_group` – Location group
- `neighbourhood` – Specific neighbourhood
- `latitude` and `longitude` – Geographic coordinates
- `room_type` – Type of accommodation
- `price` – Listing price
- `minimum_nights` – Minimum nights required
- `number_of_reviews` – Total number of reviews
- `reviews_per_month` – Average monthly reviews
- `availability_365` – Availability throughout the year
- `instant_bookable` – Instant booking status

*Note: Actual columns may vary depending on the dataset version.*

## 5. Project Structure

```text
Airbnb-Data-Analysis/
│
├── Datasets/
│   └── Airbnb_Open_Data.csv
│
├── Notebooks/
│   └── Airbnb_Analysis.ipynb
│
├── app.py
│
├── requirements.txt
│
└── README.md
```

## 6. Key Analysis Performed

### A. Location & Listings Analysis
- Distribution of Airbnb listings across neighbourhoods.
- Identification of neighbourhoods with the highest listings.
- Analysis of room types across different locations.

### B. Pricing Analysis
- Average listing prices across neighbourhoods.
- Comparison of prices by room type.
- Identification of expensive and affordable areas.
- Analysis of pricing patterns.

### C. Host Analysis
- Identification of hosts with the highest number of listings.
- Comparison of verified and unverified hosts.
- Analysis of host activity and listing distribution.

### D. Customer Preferences
- Identification of the most popular room types.
- Analysis of reviews across neighbourhoods.
- Understanding customer interest through review patterns.

### E. Availability Analysis
- Analysis of listing availability throughout the year.
- Comparison of availability across room types.
- Exploration of booking-related patterns.

## 7. Dashboard Features

The Streamlit dashboard provides:

- Interactive sidebar filters.
- Neighbourhood and room-type dropdowns.
- Host verification and instant-booking filters.
- Price range filtering.
- Key performance indicators (KPIs).
- Interactive charts and visualisations.
- Multiple analysis sections.
- Searchable dataset explorer.
- Filtered data viewing and CSV download.

## 8. Installation & Setup Guide

Follow these steps to run the project on your local system.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open the Project Folder

```bash
cd Airbnb-Data-Analysis
```

### Step 3: Install Required Libraries

```bash
pip install -r requirements.txt
```

If you do not have a `requirements.txt` file, install the libraries manually:

```bash
pip install pandas numpy matplotlib seaborn plotly streamlit
```

### Step 4: Add the Dataset

Download or obtain the Airbnb Open Data CSV file and place it inside the `Datasets` folder.

Make sure the dataset filename and the path used in `app.py` match.

### Step 5: Run the Streamlit Dashboard

```bash
streamlit run app.py
```

### Step 6: Open the Dashboard

After running the command, Streamlit will provide a local URL, usually:

```text
http://localhost:8501
```

Open this URL in your browser to explore the interactive dashboard.

## 9. How to Use the Dashboard

1. Start the dashboard using the Streamlit command.
2. Select filters from the sidebar.
3. Choose the analysis section you want to explore.
4. View the KPIs, charts, and data insights.
5. Change filters to compare different locations and property types.
6. Use the dataset explorer to search and inspect records.
7. Download the filtered dataset when required.

## 10. Expected Outcomes

This project helps users:

- Understand Airbnb listing distribution.
- Identify pricing differences across locations.
- Explore host performance and verification patterns.
- Understand customer preferences.
- Discover availability trends.
- Make informed, data-driven observations about the Airbnb rental market.

## 11. Future Improvements

- Add geographical maps to visualise listing locations.
- Integrate advanced predictive analysis for price estimation.
- Add machine learning models.
- Deploy the dashboard online.
- Include more detailed booking and customer behaviour analysis.

## 12. Author

**Project:** Airbnb Data Analysis & Interactive Dashboard

**Tools:** Python, Pandas, NumPy, Matplotlib, Seaborn, Plotly, Streamlit, Jupyter Notebook, GitHub.

---

*This project was developed for data analysis and visualisation, demonstrating practical skills in Python, Exploratory Data Analysis (EDA), data visualisation, and interactive dashboard development.*
