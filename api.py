import os
import sys
import json
import sqlite3
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

from poisson_basic import get_matches, calculate_league_averages, calculate_strengths, predict_match
from app import suggest_best_bet

last_heartbeat = time.time()

def heartbeat_monitor():
    global last_heartbeat
    while True:
        time.sleep(10)
        # Se non riceve heartbeat dal browser per 60 secondi e NON siamo su server Cloud
        if time.time() - last_heartbeat > 60 and not os.environ.get('PORT'):
            pass
            os._exit(0)

# Avvia il watchdog in background
threading.Thread(target=heartbeat_monitor, daemon=True).start()

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'football_data.db')

pass
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute('SELECT DISTINCT League FROM matches')
leagues = [row[0] for row in cursor.fetchall()]

league_data = {}
team_to_league = {}
teams = []

for league in leagues:
    # Usiamo TUTTE le stagioni per garantire di avere i dati anche delle neopromosse
    cursor.execute('SELECT HomeTeam, AwayTeam, FTHG, FTAG FROM matches WHERE League=?', (league,))
    matches = cursor.fetchall()
    avg_h, avg_a = calculate_league_averages(matches)
    strengths = calculate_strengths(matches, avg_h, avg_a)
    league_data[league] = {'avg_h': avg_h, 'avg_a': avg_a, 'strengths': strengths}
    
    for team in strengths.keys():
        team_to_league[team] = league
        if team not in teams:
            teams.append(team)

teams = sorted(teams)
conn.close()

# --- PRE-CARICAMENTO QUOTE BET365 (una volta sola all'avvio) ---
cached_fixtures = {}
try:
    import csv
    import urllib.request
    req = urllib.request.Request("https://www.football-data.co.uk/fixtures.csv", headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        lines = [line.decode('latin1') for line in response.readlines()]
        reader = csv.DictReader(lines)
        for row in reader:
            ht = row.get('HomeTeam', '')
            at = row.get('AwayTeam', '')
            if ht and at:
                cached_fixtures[f"{ht}|{at}"] = {
                    'B365H': row.get('B365H'), 'B365D': row.get('B365D'), 'B365A': row.get('B365A'),
                    'AvgH': row.get('AvgH'), 'AvgD': row.get('AvgD'), 'AvgA': row.get('AvgA')
                }
    pass
except Exception as e:
    pass


class BettingAdvisorAPI(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        # Necessario per CORS (richieste dal browser)
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header("Access-Control-Allow-Headers", "X-Requested-With")
        self.end_headers()

    def log_message(self, format, *args):
        pass # Disabilita i log su stderr per evitare crash con pythonw.exe su Windows

    def do_GET(self):
        import time
        start_t = time.time()
        try:
            self._do_GET_impl()
        except Exception as e:
            pass # Ignora o gestisci senza print per evitare crash su pythonw
        finally:
            elapsed = time.time() - start_t
            with open(r'c:\calcio\perf.log', 'a') as f:
                f.write(f"{time.strftime('%H:%M:%S')} | {self.path} | {elapsed:.3f}s\n")

    def _do_GET_impl(self):
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/heartbeat':
            global last_heartbeat
            last_heartbeat = time.time()
            self.send_response(200)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(b"OK")
            return
            
        if parsed_path.path == '/' or parsed_path.path == '':
            import os
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            idx_path = os.path.join(os.path.dirname(__file__), 'index.html')
            size = os.path.getsize(idx_path)
            self.send_header('Content-Length', str(size))
            self.end_headers()
            with open(idx_path, 'rb') as f:
                self.wfile.write(f.read())
            return
            
        if parsed_path.path == '/teams':
            league_names = {'I1': 'Serie A (Italia)', 'I2': 'Serie B (Italia)', 'E0': 'Premier League (Inghilterra)', 'SP1': 'La Liga (Spagna)', 'D1': 'Bundesliga (Germania)', 'F1': 'Ligue 1 (Francia)', 'N1': 'Eredivisie (Olanda)', 'P1': 'Liga Portugal'}
            
            response_data = []
            for l_code, l_name in league_names.items():
                league_teams = sorted([t for t, l in team_to_league.items() if l == l_code])
                response_data.append({
                    'id': l_code,
                    'name': l_name,
                    'teams': league_teams
                })
                
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            return
            
        elif parsed_path.path == '/fixtures':
            query = parse_qs(parsed_path.query)
            league_code = query.get('league', [''])[0]
            
            import urllib.request
            from datetime import datetime, timedelta
            
            # Mappatura dai nostri codici a TheSportsDB
            sdb_map = {
                'I1': '4332',
                'I2': '4338',
                'E0': '4328',
                'SP1': '4335',
                'F1': '4334',
                'D1': '4331',
                'N1': '4337',
                'P1': '4344'
            }
            
            sdb_code = sdb_map.get(league_code)
            fixtures = []
            
            if sdb_code:
                try:
                    now = datetime.utcnow()
                    
                    url = f"https://www.thesportsdb.com/api/v1/json/3/eventsnextleague.php?id={sdb_code}"
                    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(req) as response:
                        data = json.loads(response.read().decode('utf-8'))
                        
                        for event in data.get('events') or []:
                            try:
                                date_str = event['strTimestamp']
                                match_dt = datetime.fromisoformat(date_str)
                                
                                if match_dt.date() >= now.date():
                                    
                                    home_team = event['strHomeTeam']
                                    away_team = event['strAwayTeam']
                                            
                                    local_hour = (match_dt.hour + 2) % 24
                                    time_str = f"{local_hour:02d}:{match_dt.minute:02d}"
                                    
                                    status = ""
                                    if match_dt < now:
                                        status = " (Iniziata)"
                                        
                                    day_label = ""
                                    if match_dt.date() == now.date():
                                        day_label = "Oggi"
                                    elif match_dt.date() == (now.date() + timedelta(days=1)):
                                        day_label = "Domani"
                                    else:
                                        day_label = match_dt.strftime('%d/%m')
                                        
                                    fixtures.append({
                                        'home': home_team,
                                        'away': away_team,
                                        'time': time_str,
                                        'status': status,
                                        'day': day_label,
                                        'datetime': f"{time_str}{status}"
                                    })
                            except Exception as e:
                                continue
                except Exception as e:
                    pass
                    
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(fixtures).encode('utf-8'))
            return
            
        elif parsed_path.path == '/predict':
            query = parse_qs(parsed_path.query)
            home_input = query.get('home', [''])[0]
            away_input = query.get('away', [''])[0]
            
            def match_team(input_name, db_teams):
                import unicodedata
                def normalize(s):
                    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()
                    
                input_norm = normalize(input_name)
                
                # 1. Alias manuali noti
                aliases = {
                    'manchester city': 'Man City',
                    'manchester united': 'Man United',
                    'nottingham forest': "Nott'm Forest",
                    'wolverhampton wanderers': 'Wolves',
                    'internazionale': 'Inter',
                    'paris saint-germain': 'Paris SG',
                    'borussia monchengladbach': "M'gladbach",
                    'eintracht frankfurt': 'Ein Frankfurt',
                    '1. fc koln': 'FC Koln',
                    '1. fc heidenheim 1846': 'Heidenheim',
                    'bayer leverkusen': 'Leverkusen',
                    'borussia dortmund': 'Dortmund',
                    'vfb stuttgart': 'Stuttgart',
                    'rb leipzig': 'RB Leipzig',
                    'atletico madrid': 'Ath Madrid',
                    'athletic club': 'Ath Bilbao'
                }
                if input_norm in aliases:
                    return aliases[input_norm]
                
                # 2. Match esatto o substring (senza accenti)
                for t in db_teams:
                    t_norm = normalize(t)
                    if input_norm == t_norm or input_norm in t_norm or t_norm in input_norm:
                        return t
                        
                # 3. Match per parola (se almeno una parola significativa > 3 lettere combacia)
                i_words = set(w for w in input_norm.replace('-', ' ').split() if len(w) > 3)
                for t in db_teams:
                    t_words = set(w for w in normalize(t).replace('-', ' ').split() if len(w) > 3)
                    if i_words.intersection(t_words):
                        return t
                        
                return None

            home_match = match_team(home_input, teams)
            away_match = match_team(away_input, teams)
            
            if not home_match or not away_match:
                self.send_error_json(404, f"Squadre non trovate: {home_input} / {away_input}")
                return
                
            league = team_to_league.get(home_match)
            l_data = league_data.get(league)
            
            if not l_data:
                self.send_error_json(400, "Errore nel recupero dati del campionato.")
                return
                
            # Controllo infortuni attaccanti titolari
            home_penalty = 1.0
            away_penalty = 1.0
            
            try:
                import urllib.request, urllib.parse
                import xml.etree.ElementTree as ET
                
                striker_words = ['attaccante', 'bomber', 'centravanti', 'punta', 'goleador']
                
                for is_home, team in [(True, home_input), (False, away_input)]:
                    q = urllib.parse.quote(f"{team} infortuni squalificati titolari")
                    url = f"https://news.google.com/rss/search?q={q}&hl=it&gl=IT&ceid=IT:it"
                    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                    resp = urllib.request.urlopen(req, timeout=2).read()
                    root = ET.fromstring(resp)
                    items = root.findall('.//item')[:2]
                    
                    penalty_applied = False
                    for item in items:
                        title = item.find('title').text.lower()
                        if any(w in title for w in striker_words):
                            penalty_applied = True
                            break
                            
                    if penalty_applied:
                        if is_home: home_penalty = 0.85
                        else: away_penalty = 0.85
            except Exception as e:
                pass # Ignora errori di rete per non bloccare il calcolo
                
            pred = predict_match(home_match, away_match, l_data['strengths'], l_data['avg_h'], l_data['avg_a'], home_penalty, away_penalty)
            if not pred:
                self.send_error_json(400, "Dati insufficienti per una delle due squadre.")
                return

            suggestions = suggest_best_bet(pred)
            
            mg_casa_13 = sum(prob for score, prob in pred['Matrix'].items() if 1 <= int(score.split('-')[0]) <= 3)
            mg_fuori_13 = sum(prob for score, prob in pred['Matrix'].items() if 1 <= int(score.split('-')[1]) <= 3)
            
            # --- QUOTE BET365 DALLA CACHE (istantaneo) ---
            b365_h, b365_d, b365_a = None, None, None
            fix_key = f"{home_match}|{away_match}"
            if fix_key in cached_fixtures:
                f = cached_fixtures[fix_key]
                b365_h = f.get('B365H') or f.get('AvgH')
                b365_d = f.get('B365D') or f.get('AvgD')
                b365_a = f.get('B365A') or f.get('AvgA')
            
            response_data = {
                'match': f"{home_match} vs {away_match}",
                'exp_home': round(pred['ExpHomeGoals'], 2),
                'exp_away': round(pred['ExpAwayGoals'], 2),
                'prob_1': round(pred['1'] * 100, 1),
                'prob_X': round(pred['X'] * 100, 1),
                'prob_2': round(pred['2'] * 100, 1),
                'mg_casa_13': round(mg_casa_13 * 100, 1),
                'mg_fuori_13': round(mg_fuori_13 * 100, 1),
                'b365_1': b365_h,
                'b365_X': b365_d,
                'b365_2': b365_a,
                'suggestions': suggestions
            }
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
        
        elif parsed_path.path == '/news':
            query = parse_qs(parsed_path.query)
            home_input = query.get('home', [''])[0]
            away_input = query.get('away', [''])[0]
            
            news_insights = []
            try:
                import urllib.request
                import urllib.parse
                import xml.etree.ElementTree as ET
                
                for team in [home_input, away_input]:
                    # Ricerca raffinata per dare priorità a infortuni dei titolari
                    q = urllib.parse.quote(f"{team} infortuni squalificati titolari")
                    url = f"https://news.google.com/rss/search?q={q}&hl=it&gl=IT&ceid=IT:it"
                    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                    resp = urllib.request.urlopen(req).read()
                    root = ET.fromstring(resp)
                    
                    items = root.findall('.//item')[:2]
                    if items:
                        for item in items:
                            title = item.find('title').text.replace(' - ' + (item.find('source').text if item.find('source') is not None else ''), '')
                            source = item.find('source').text if item.find('source') is not None else 'News'
                            news_insights.append(f"📡 <b>{team}</b> ({source}): {title}")
                    else:
                        news_insights.append(f"✅ <b>{team}</b>: Nessuna notizia di infortuni o squalifiche rilevata.")
            except Exception as e:
                news_insights.append(f"❌ Errore nella ricerca notizie: {e}")
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'news_insights': news_insights}).encode('utf-8'))
        
        else:
            self.send_error_json(404, "Endpoint non trovato. Usa /predict?home=X&away=Y")

    def send_error_json(self, code, message):
        self.send_response(code)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps({'error': message}).encode('utf-8'))

def run(server_class=HTTPServer, handler_class=BettingAdvisorAPI):
    port = int(os.environ.get('PORT', 5000))
    server_address = ('0.0.0.0', port)
    httpd = server_class(server_address, handler_class)
    httpd.serve_forever()

if __name__ == '__main__':
    run()
