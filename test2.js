const https = require('https');

https.get('https://www.football-data.co.uk/mmz4281/2627/E0.csv', (res) => {
    let data = '';
    res.on('data', chunk => data += chunk);
    res.on('end', () => {
        const parsed = parseAndCalculateStats(data);
        console.log(Object.keys(parsed.strengths));
    });
});

function parseAndCalculateStats(csv) {
    const lines = csv.split('\n').filter(l => l.trim() !== '');
    if(lines.length < 2) return null;
    const headers = lines[0].split(',').map(h => h.trim());
    const matches = [];
    for(let i=1; i<lines.length; i++) {
        const row = lines[i].split(',');
        const obj = {};
        headers.forEach((h, idx) => { obj[h] = row[idx] ? row[idx].trim() : ''; });
        if(obj.HomeTeam && obj.AwayTeam) matches.push(obj);
    }
    
    let total_hg = 0, total_ag = 0, total_m = 0;
    const teams = {};
    
    matches.forEach(m => {
        if(m.FTHG === '' || m.FTAG === '') return;
        const hg = parseInt(m.FTHG), ag = parseInt(m.FTAG);
        total_hg += hg; total_ag += ag; total_m++;
        
        if(!teams[m.HomeTeam]) teams[m.HomeTeam] = {hm:0, am:0, hg:0, ag:0, hc:0, ac:0};
        if(!teams[m.AwayTeam]) teams[m.AwayTeam] = {hm:0, am:0, hg:0, ag:0, hc:0, ac:0};
        
        teams[m.HomeTeam].hm++; teams[m.HomeTeam].hg += hg; teams[m.HomeTeam].hc += ag;
        teams[m.AwayTeam].am++; teams[m.AwayTeam].ag += ag; teams[m.AwayTeam].ac += hg;
    });
    
    const avg_h = total_m > 0 ? total_hg / total_m : 1;
    const avg_a = total_m > 0 ? total_ag / total_m : 1;
    
    const strengths = {};
    for(let t in teams) {
        const hm = teams[t].hm, am = teams[t].am;
        strengths[t] = {
            att_h: hm > 0 ? (teams[t].hg / hm) / avg_h : 1.0,
            def_h: hm > 0 ? (teams[t].hc / hm) / avg_a : 1.0,
            att_a: am > 0 ? (teams[t].ag / am) / avg_a : 1.0,
            def_a: am > 0 ? (teams[t].ac / am) / avg_h : 1.0
        };
    }
    
    return { strengths, avg_h, avg_a, matches };
}
