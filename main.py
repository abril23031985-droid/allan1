import os
from src.downloader import download_data
from src.cleaner import clean_data
from src.storage import save_to_sqlite

def main():
    # Configuration
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RAW_DIR = os.path.join(BASE_DIR, 'data', 'raw')
    PROCESSED_DIR = os.path.join(BASE_DIR, 'data', 'processed')
    DB_PATH = os.path.join(PROCESSED_DIR, 'football_data.db')
    
    # Serie A (I1), Serie B (I2), Premier League (E0), La Liga (SP1), Ligue 1 (F1), Bundesliga (D1), Eredivisie (N1), Liga Portugal (P1)
    LEAGUES = ['I1', 'I2', 'E0', 'SP1', 'F1', 'D1', 'N1', 'P1']
    # Ultima stagione (2526) e stagione in corso (2627)
    SEASONS = ['2526', '2627']
    
    print("--- 1. Downloading historical data/results ---")
    raw_files = download_data(LEAGUES, SEASONS, RAW_DIR)
    
    print("\n--- 2. Cleaning Data ---")
    if raw_files:
        clean_data_list = clean_data(raw_files)
        print(f"Processed {len(clean_data_list)} matches successfully.")
        
        if clean_data_list:
            print("\n--- 3. Saving Data ---")
            save_to_sqlite(clean_data_list, DB_PATH)
        else:
            print("No valid matches found to save.")
    else:
        print("No files to process.")

if __name__ == "__main__":
    main()
