# 2025/05/26
# A small script to curate information from the ecoevojobs: https://docs.google.com/spreadsheets/d/1P7BfU0emdcGFVIWIs_erFxyy0UGXXORw7h0rpU19gQ8/edit?gid=1219796980#gid=1219796980
# I am looking for tenure-track AP jobs for research worldwide.
# My research areas are: population genetics, computational biology, human disease, natural selection, adaptation, virus, evolutionary biology.
# Please let me know if I have removed any relevant information! Thank you for your help! 
# Hope we all find our ideal jobs :)
# Also, I'll really appreciate if you would like to share more job information!
# Please feel free to add it either in the ecoevojobs spreadsheet or by contacting me directly.

# Step 0: download the google sheet and save the page that you want to look at.

import os
import pandas as pd


dir="/Users/test/c6googledrive/projects/job_2025/ecoevolist" # Change it to your directory.
os.chdir(dir)
file="ecoevojobs.net_250822.csv" # Change it to your file name.


# First, find the line number where header starts
with open(file) as f:
    for i, line in enumerate(f):
        if line.startswith("Timestamp"):  # stop when find the header
            header_line = i
            break

# Now read the CSV starting from that header line
df = pd.read_csv(file, skiprows=header_line)
print(df.head())

#1. clean empty rows
# remove rows with missing values in all the first three columns
df = df.dropna(subset=['Timestamp', 'Institution', 'Location'], how='all')

# 2. clean by rank
# remove the rows with Rank including ["assoc","head", Full Prof, director, chair, dean, curator]
# Reagardless of the case
df = df[~df['Rank'].str.contains("assoc|head|prof|director|chair|dean|curator", case=False, na=False)]

# 3. curate jobs that has not due
# The review date is month/day/year, month can be 1 or 2 digits. remove the rows that pass today's date
# Clean and parse review dates
df['review_date_clean'] = df['Review Date'].astype(str).str.strip()
df['review_date_parsed'] = pd.to_datetime(
    df['review_date_clean'],
    errors='coerce', 
    infer_datetime_format=True
)
# Today's date (normalized to midnight)
today = pd.Timestamp.today().normalize()
# Keep rows where review_date is missing OR not due yet
df_today = df[(df['review_date_parsed'].isna()) | (df['review_date_parsed'] >= today)]
# Sort by review date, putting missing dates at the end
df_today = df_today.sort_values(
    by=['review_date_parsed'], 
    ascending=True, 
    na_position='last'
)
# Drop helper columns
df_today = df_today.drop(columns=['review_date_clean', 'review_date_parsed'])


# 4.Clean by "Position Type"
# Remove "Non-TS" "Instructor",
df_today = df_today[~df_today['Position Type'].str.contains("Non-TS|Instructor", case=False, na=False)]

# 5. Group table by Location and write output separately, also save the NA rows in a separate file
def assign_region(location):
    if pd.isna(location):
        return 'NA'
    location = location.lower()

    us_states = [
        'alabama', 'alaska', 'arizona', 'arkansas', 'california', 'colorado', 'connecticut',
        'delaware', 'florida', 'georgia', 'hawaii', 'idaho', 'illinois', 'indiana', 'iowa',
        'kansas', 'kentucky', 'louisiana', 'maine', 'maryland', 'massachusetts', 'michigan',
        'minnesota', 'mississippi', 'missouri', 'montana', 'nebraska', 'nevada', 'new hampshire',
        'new jersey', 'new mexico', 'new york', 'north carolina', 'north dakota', 'ohio',
        'oklahoma', 'oregon', 'pennsylvania', 'rhode island', 'south carolina', 'south dakota',
        'tennessee', 'texas', 'utah', 'vermont', 'virginia', 'washington', 'west virginia',
        'wisconsin', 'wyoming'
    ]

    europe_keywords = ['europe', 'uk', 'united kingdom', 'germany', 'france', 'spain', 'italy',
                      'netherlands', 'sweden', 'switzerland', 'norway', 'denmark', 'finland',
                      'belgium', 'austria', 'ireland', 'poland', 'portugal', 'greece', 'russia']

    australia_keywords = ['australia', 'melbourne', 'sydney', 'canberra', 'brisbane', 'perth']

    asia_keywords = ['china', 'japan', 'india', 'asia', 'singapore', 'south korea', 'hong kong',
                    'taiwan', 'thailand', 'vietnam', 'malaysia', 'indonesia', 'philippines']

    if any(kw in location for kw in ['united states', 'usa', 'us', 'america']):
        return 'United States'
    if any(state in location for state in us_states):
        return 'United States'
    if any(kw in location for kw in europe_keywords):
        return 'Europe'
    if any(kw in location for kw in australia_keywords):
        return 'Australia'
    if any(kw in location for kw in asia_keywords):
        return 'Asia'

    return 'Others'

# Assign regions
df_today['Region'] = df_today['Location'].apply(assign_region)

from datetime import datetime
# Date prefix for filenames
today_str = datetime.today().strftime("%y%m%d")

# Save NA separately
na_rows = df_today[df_today['Region'] == 'NA']
if not na_rows.empty:
    na_output = f"{today_str}_ecoevojobs_Location_NA.csv"
    na_rows.to_csv(na_output, index=False)
    print(f"Saved {len(na_rows)} jobs with NA Location to {na_output}")

# Save by Region groups except NA
for region, group in df_today[df_today['Region'] != 'NA'].groupby('Region'):
    safe_region = region.replace(' ', '_')
    output_file = f"{today_str}_ecoevojobs_{safe_region}.csv"
    group.to_csv(output_file, index=False)
    print(f"Saved {len(group)} jobs for {region} to {output_file}")

