Set oWS = WScript.CreateObject(" "WScript.Shell)  
sLinkFile = C:\Users\Alln\Desktop\AI" Betting "Pro.lnk  
Set oLink = oWS.CreateShortcut(sLinkFile)  
oLink.TargetPath = C:\calcio\Avvia_AI_Betting.bat  
oLink.IconLocation = C:\calcio\icon.ico  
oLink.Save  
