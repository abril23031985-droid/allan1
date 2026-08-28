import sqlite3
import math

def get_matches(db_path, league, season):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT HomeTeam, AwayTeam, FTHG, FTAG 
        FROM matches 
        WHERE League=? AND Season=?
    ''', (league, season))
    rows = cursor.fetchall()
    conn.close()
    return rows

def calculate_league_averages(matches):
    total_matches = len(matches)
    if total_matches == 0:
        return 0, 0
    total_home_goals = sum(m[2] for m in matches)
    total_away_goals = sum(m[3] for m in matches)
    return total_home_goals / total_matches, total_away_goals / total_matches

def calculate_strengths(matches, avg_home_goals, avg_away_goals):
    team_stats = {}
    for home, away, hg, ag in matches:
        if home not in team_stats:
            team_stats[home] = {'HG': 0, 'HC': 0, 'HM': 0, 'AG': 0, 'AC': 0, 'AM': 0}
        if away not in team_stats:
            team_stats[away] = {'HG': 0, 'HC': 0, 'HM': 0, 'AG': 0, 'AC': 0, 'AM': 0}
            
        team_stats[home]['HG'] += hg
        team_stats[home]['HC'] += ag
        team_stats[home]['HM'] += 1
        
        team_stats[away]['AG'] += ag
        team_stats[away]['AC'] += hg
        team_stats[away]['AM'] += 1
        
    strengths = {}
    for team, stats in team_stats.items():
        # Se una neopromossa non ha ancora giocato in casa o in trasferta, assegniamo forza media (1.0)
        home_atk = (stats['HG'] / stats['HM']) / avg_home_goals if stats['HM'] > 0 and avg_home_goals > 0 else 1.0
        home_def = (stats['HC'] / stats['HM']) / avg_away_goals if stats['HM'] > 0 and avg_away_goals > 0 else 1.0
        away_atk = (stats['AG'] / stats['AM']) / avg_away_goals if stats['AM'] > 0 and avg_away_goals > 0 else 1.0
        away_def = (stats['AC'] / stats['AM']) / avg_home_goals if stats['AM'] > 0 and avg_home_goals > 0 else 1.0
        
        strengths[team] = {
            'HomeAttack': home_atk,
            'HomeDefense': home_def,
            'AwayAttack': away_atk,
            'AwayDefense': away_def
        }
    return strengths

def poisson_probability(lmbda, k):
    return (math.exp(-lmbda) * (lmbda ** k)) / math.factorial(k)

def predict_match(home_team, away_team, strengths, avg_home_goals, avg_away_goals, home_penalty=1.0, away_penalty=1.0, max_goals=10):
    if home_team not in strengths or away_team not in strengths:
        return None
        
    home_exp_goals = strengths[home_team]['HomeAttack'] * strengths[away_team]['AwayDefense'] * avg_home_goals * home_penalty
    away_exp_goals = strengths[away_team]['AwayAttack'] * strengths[home_team]['HomeDefense'] * avg_away_goals * away_penalty
    
    prob_matrix = {}
    p_home = 0
    p_draw = 0
    p_away = 0
    
    for hg in range(max_goals + 1):
        for ag in range(max_goals + 1):
            prob = poisson_probability(home_exp_goals, hg) * poisson_probability(away_exp_goals, ag)
            prob_matrix[f"{hg}-{ag}"] = prob
            
            if hg > ag:
                p_home += prob
            elif hg == ag:
                p_draw += prob
            else:
                p_away += prob
                
    return {
        'ExpHomeGoals': home_exp_goals,
        'ExpAwayGoals': away_exp_goals,
        '1': p_home,
        'X': p_draw,
        '2': p_away,
        'Matrix': prob_matrix
    }

if __name__ == "__main__":
    db = "../data/processed/football_data.db"
    import os
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'processed', 'football_data.db')
    
    print("Calcolo Forze - Serie A (Ultima Stagione - 2526)")
    matches = get_matches(db_path, 'I1', '2526')
    avg_h, avg_a = calculate_league_averages(matches)
    
    strengths = calculate_strengths(matches, avg_h, avg_a)
    
    print(f"\nMedia Gol Casa: {avg_h:.2f} | Media Gol Trasferta: {avg_a:.2f}")
    
    # Esempio: Juventus vs Milan
    teams_to_test = [t for t in strengths.keys() if 'Juv' in t or 'Milan' in t]
    if len(teams_to_test) >= 2:
        pred = predict_match(teams_to_test[0], teams_to_test[1], strengths, avg_h, avg_a)
        if pred:
            print(f"\nPredizione: {teams_to_test[0]} vs {teams_to_test[1]}")
            print(f"Goal Attesi: {pred['ExpHomeGoals']:.2f} - {pred['ExpAwayGoals']:.2f}")
            print(f"Prob 1: {pred['1']*100:.1f}%")
            print(f"Prob X: {pred['X']*100:.1f}%")
            print(f"Prob 2: {pred['2']*100:.1f}%")
