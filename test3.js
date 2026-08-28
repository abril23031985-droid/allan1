const dbTeams = ['Arsenal', 'Coventry', 'Hull', 'Man United', 'Everton', 'Crystal Palace', 'Ipswich', 'Sunderland', "Nott'm Forest", 'Leeds', 'Brentford', 'Tottenham', 'Brighton', 'Aston Villa', 'Man City', 'Bournemouth', 'Newcastle', 'Liverpool', 'Fulham', 'Chelsea'];
function matchTeam(input, db_teams) {
    input = input.toLowerCase();
    const aliases = {
        'manchester city': 'Man City', 'manchester united': 'Man United',
        'nottingham forest': "Nott'm Forest", 'wolverhampton wanderers': 'Wolves',
        'internazionale': 'Inter', 'paris saint-germain': 'Paris SG',
        'borussia mönchengladbach': "M'gladbach", 'eintracht frankfurt': 'Ein Frankfurt',
        '1. fc köln': 'FC Koln', '1. fc heidenheim 1846': 'Heidenheim',
        'bayer leverkusen': 'Leverkusen', 'borussia dortmund': 'Dortmund',
        'vfb stuttgart': 'Stuttgart', 'rb leipzig': 'RB Leipzig'
    };
    if(aliases[input]) return aliases[input];
    for(let t of db_teams) { if(t.toLowerCase() === input || t.toLowerCase().includes(input) || input.includes(t.toLowerCase())) return t; }
    const i_words = input.replace('-', ' ').split(' ').filter(w => w.length>3);
    for(let t of db_teams) {
        const t_words = t.toLowerCase().replace('-', ' ').split(' ').filter(w => w.length>3);
        if(i_words.some(w => t_words.includes(w))) return t;
    }
    return input;
}

console.log(matchTeam('Crystal Palace', dbTeams));
console.log(matchTeam('Nottingham Forest', dbTeams));
