import sqlite3
import os
import sys

# Aggiungiamo la cartella src al path per poter importare poisson_basic
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
from poisson_basic import get_matches, calculate_league_averages, calculate_strengths, predict_match

def suggest_best_bet(pred):
    """
    Analizza la matrice di probabilità e suggerisce la scommessa più sicura includendo la Quota Reale.
    """
    best_bets = []
    
    def q_real(prob):
        return f" | Q.Reale: {(1 / prob):.2f}" if prob > 0 else ""
    
    # 1X2
    if pred['1'] > 0.50: best_bets.append(f"Esito Finale 1 ({pred['1']*100:.1f}%{q_real(pred['1'])})")
    elif pred['2'] > 0.50: best_bets.append(f"Esito Finale 2 ({pred['2']*100:.1f}%{q_real(pred['2'])})")
    elif pred['X'] > 0.40: best_bets.append(f"Pareggio X ({pred['X']*100:.1f}%{q_real(pred['X'])})")
    
    # Doppia Chance
    dc_1x = pred['1'] + pred['X']
    dc_x2 = pred['X'] + pred['2']
    dc_12 = pred['1'] + pred['2']
    if dc_1x > 0.75: best_bets.append(f"Doppia Chance 1X ({dc_1x*100:.1f}%{q_real(dc_1x)})")
    elif dc_x2 > 0.75: best_bets.append(f"Doppia Chance X2 ({dc_x2*100:.1f}%{q_real(dc_x2)})")
    
    # Under/Over 2.5
    under_25 = sum(prob for score, prob in pred['Matrix'].items() if sum(map(int, score.split('-'))) < 2.5)
    over_25 = 1 - under_25
    if over_25 > 0.60: best_bets.append(f"Over 2.5 ({over_25*100:.1f}%{q_real(over_25)})")
    elif under_25 > 0.60: best_bets.append(f"Under 2.5 ({under_25*100:.1f}%{q_real(under_25)})")
    
    # Gol / No Gol
    gol = sum(prob for score, prob in pred['Matrix'].items() if int(score.split('-')[0]) > 0 and int(score.split('-')[1]) > 0)
    no_gol = 1 - gol
    if gol > 0.60: best_bets.append(f"Gol (Entrambe segnano) ({gol*100:.1f}%{q_real(gol)})")
    elif no_gol > 0.60: best_bets.append(f"No Gol ({no_gol*100:.1f}%{q_real(no_gol)})")
    
    # Multigol Casa 1-3 e Fuoricasa 1-3
    mg_casa_13 = sum(prob for score, prob in pred['Matrix'].items() if 1 <= int(score.split('-')[0]) <= 3)
    mg_fuori_13 = sum(prob for score, prob in pred['Matrix'].items() if 1 <= int(score.split('-')[1]) <= 3)
    
    if mg_casa_13 > 0.75: best_bets.append(f"Multigol Casa 1-3 ({mg_casa_13*100:.1f}%{q_real(mg_casa_13)})")
    if mg_fuori_13 > 0.75: best_bets.append(f"Multigol Trasferta 1-3 ({mg_fuori_13*100:.1f}%{q_real(mg_fuori_13)})")
    
    return best_bets

def main():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'processed', 'football_data.db')
    
    if not os.path.exists(db_path):
        print("Database non trovato. Esegui prima main.py per acquisire i dati.")
        return

    print("========================================")
    print("   AI BETTING ADVISOR - POISSON MODEL   ")
    print("========================================")
    
    # Facciamo scegliere la lega. Per semplicità usiamo l'ultima stagione come riferimento delle forze attuali
    league_map = {'1': 'I1', '2': 'E0', '3': 'SP1', '4': 'F1', '5': 'D1'}
    print("\nScegli il campionato:")
    print("1. Serie A")
    print("2. Premier League")
    print("3. La Liga")
    print("4. Ligue 1")
    print("5. Bundesliga")
    l_choice = input("Scelta (1-5): ").strip()
    
    league = league_map.get(l_choice, 'I1')
    
    print("\nCaricamento statistiche e calcolo forze d'attacco/difesa in corso...")
    # Carichiamo i dati della stagione corrente e passata per avere statistiche più solide
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT HomeTeam FROM matches WHERE League=?', (league,))
    teams = sorted([row[0] for row in cursor.fetchall()])
    conn.close()
    
    # Usiamo 2526 come base forte, o 2627 se ci sono abbastanza partite
    matches = get_matches(db_path, league, '2526')
    avg_h, avg_a = calculate_league_averages(matches)
    strengths = calculate_strengths(matches, avg_h, avg_a)
    
    print(f"\nSquadre disponibili in questo campionato: {', '.join(teams)}")
    
    while True:
        print("\n--- NUOVA ANALISI ---")
        home = input("Inserisci squadra IN CASA (es. Milan): ").strip()
        away = input("Inserisci squadra IN TRASFERTA (es. Juventus): ").strip()
        
        # Fuzzy matching basico
        home_match = next((t for t in teams if home.lower() in t.lower()), None)
        away_match = next((t for t in teams if away.lower() in t.lower()), None)
        
        if not home_match or not away_match:
            print("Squadre non trovate. Riprova. Assicurati di scriverle correttamente.")
            continue
            
        print(f"\nGenerazione pronostico per: {home_match} vs {away_match}")
        pred = predict_match(home_match, away_match, strengths, avg_h, avg_a)
        
        if not pred:
            print("Dati insufficienti per una o entrambe le squadre.")
            continue
            
        print("\n--- PROBABILITÀ CALCOLATE ---")
        print(f"Goal Attesi: {home_match} {pred['ExpHomeGoals']:.2f} - {pred['ExpAwayGoals']:.2f} {away_match}")
        print(f"1 (Vittoria Casa) : {pred['1']*100:.1f}%")
        print(f"X (Pareggio)      : {pred['X']*100:.1f}%")
        print(f"2 (Vittoria Tras.): {pred['2']*100:.1f}%")
        
        print("\n--- I MIEI CONSIGLI DI SCOMMESSA (ALTA PROBABILITÀ) ---")
        suggestions = suggest_best_bet(pred)
        if suggestions:
            for s in suggestions:
                print(f"✅ {s}")
        else:
            print("⚠️ Nessuna giocata ad altissima probabilità trovata. Partita troppo incerta.")
            
        cont = input("\nVuoi analizzare un'altra partita? (s/n): ").strip().lower()
        if cont != 's':
            break

if __name__ == "__main__":
    main()
