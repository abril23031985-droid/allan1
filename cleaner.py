import csv
import os
from datetime import datetime

def parse_date(date_str):
    # football-data dates can be dd/mm/yy or dd/mm/yyyy
    for fmt in ('%d/%m/%y', '%d/%m/%Y'):
        try:
            return datetime.strptime(date_str, fmt).strftime('%Y-%m-%d')
        except ValueError:
            pass
    return None

def clean_data(raw_files):
    """
    Reads raw CSVs, extracts needed columns, formats dates using built-in csv.
    Returns a list of dictionaries.
    """
    # Espandiamo le colonne per estrarre tutti i dati statistici e le quote principali
    needed_columns = [
        'Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', 
        'HS', 'AS', 'HST', 'AST', 'HF', 'AF', 'HC', 'AC', 'HY', 'AY', 'HR', 'AR',
        'B365H', 'B365D', 'B365A'
    ]
    all_data = []
    
    for file in raw_files:
        filename = os.path.basename(file)
        try:
            league, season = filename.replace('.csv', '').split('_')
        except ValueError:
            league, season = 'Unknown', 'Unknown'

        try:
            with open(file, 'r', encoding='latin1') as f:
                reader = csv.DictReader(f)
                
                if not reader.fieldnames:
                    continue
                missing_cols = [col for col in needed_columns if col not in reader.fieldnames]
                if missing_cols:
                    print(f"Warning: {file} is missing some advanced columns, but we will proceed.")

                
                for row in reader:
                    # Skip rows with missing critical data
                    if not row.get('FTHG') or not row.get('FTAG') or not row.get('HomeTeam') or not row.get('AwayTeam') or not row.get('Date'):
                        continue
                    
                    parsed_date = parse_date(row['Date'])
                    if not parsed_date:
                        continue
                        
                    try:
                        fthg = int(row['FTHG'])
                        ftag = int(row['FTAG'])
                    except ValueError:
                        continue # invalid goals

                    # Helper per parsare int o float in modo sicuro
                    def safe_float(val): return float(val) if val else 0.0
                    def safe_int(val): return int(val) if val else 0

                    all_data.append({
                        'Date': parsed_date,
                        'HomeTeam': row.get('HomeTeam', '').strip(),
                        'AwayTeam': row.get('AwayTeam', '').strip(),
                        'FTHG': fthg,
                        'FTAG': ftag,
                        'HomeShots': safe_int(row.get('HS')),
                        'AwayShots': safe_int(row.get('AS')),
                        'HomeShotsTarget': safe_int(row.get('HST')),
                        'AwayShotsTarget': safe_int(row.get('AST')),
                        'HomeCorners': safe_int(row.get('HC')),
                        'AwayCorners': safe_int(row.get('AC')),
                        'HomeYellows': safe_int(row.get('HY')),
                        'AwayYellows': safe_int(row.get('AY')),
                        'HomeReds': safe_int(row.get('HR')),
                        'AwayReds': safe_int(row.get('AR')),
                        'B365H': safe_float(row.get('B365H')),
                        'B365D': safe_float(row.get('B365D')),
                        'B365A': safe_float(row.get('B365A')),
                        'League': league,
                        'Season': season
                    })
                    
        except Exception as e:
            print(f"Error processing {file}: {e}")
            
    return all_data
