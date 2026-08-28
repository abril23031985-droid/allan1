Set oWS = WScript.CreateObject("WScript.Shell")
sLinkFile = "C:\Users\Alln\Desktop\AI Betting Pro.lnk"
Set oLink = oWS.CreateShortcut(sLinkFile)
oLink.TargetPath = "C:\calcio\Avvia_Goldbet_AI.bat"
oLink.WorkingDirectory = "C:\calcio\"
oLink.IconLocation = "C:\calcio\icona_app.ico"
oLink.Save
