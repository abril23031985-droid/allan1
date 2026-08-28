import sqlite3
import os

def save_to_sqlite(data_list, db_path, table_name='matches'):
    """
    Saves a list of dictionaries to SQLite.
    """
    if not data_list:
        print("Data is empty. Nothing to save.")
        return
        
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    print(f"Saving {len(data_list)} records to {db_path} in table '{table_name}'...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create table
    cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS {table_name} (
            Date TEXT,
            HomeTeam TEXT,
            AwayTeam TEXT,
            FTHG INTEGER,
            FTAG INTEGER,
            HomeShots INTEGER,
            AwayShots INTEGER,
            HomeShotsTarget INTEGER,
            AwayShotsTarget INTEGER,
            HomeCorners INTEGER,
            AwayCorners INTEGER,
            HomeYellows INTEGER,
            AwayYellows INTEGER,
            HomeReds INTEGER,
            AwayReds INTEGER,
            B365H REAL,
            B365D REAL,
            B365A REAL,
            League TEXT,
            Season TEXT
        )
    ''')
    
    # Clear existing data for simplicity
    cursor.execute(f'DELETE FROM {table_name}')
    
    # Insert data
    insert_query = f'''
        INSERT INTO {table_name} (
            Date, HomeTeam, AwayTeam, FTHG, FTAG, 
            HomeShots, AwayShots, HomeShotsTarget, AwayShotsTarget, 
            HomeCorners, AwayCorners, HomeYellows, AwayYellows, HomeReds, AwayReds, 
            B365H, B365D, B365A, League, Season
        )
        VALUES (
            :Date, :HomeTeam, :AwayTeam, :FTHG, :FTAG, 
            :HomeShots, :AwayShots, :HomeShotsTarget, :AwayShotsTarget, 
            :HomeCorners, :AwayCorners, :HomeYellows, :AwayYellows, :HomeReds, :AwayReds, 
            :B365H, :B365D, :B365A, :League, :Season
        )
    '''
    cursor.executemany(insert_query, data_list)
    
    conn.commit()
    conn.close()
    print("Save complete.")
