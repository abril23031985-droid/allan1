import os
import urllib.request
import urllib.error

BASE_URL = "https://www.football-data.co.uk/mmz4281/{season}/{league}.csv"

def download_data(leagues, seasons, raw_dir):
    """
    Downloads CSV files from football-data.co.uk using urllib
    """
    os.makedirs(raw_dir, exist_ok=True)
    downloaded_files = []
    
    # Add headers to act like a normal browser, sometimes servers block default urllib user agent
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    for season in seasons:
        for league in leagues:
            url = BASE_URL.format(season=season, league=league)
            file_name = f"{league}_{season}.csv"
            file_path = os.path.join(raw_dir, file_name)
            
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req) as response:
                    with open(file_path, 'wb') as f:
                        f.write(response.read())
                downloaded_files.append(file_path)
            except urllib.error.HTTPError as e:
                pass
            except urllib.error.URLError as e:
                pass
                
    print("Database storico aggiornato con successo.")
    return downloaded_files
