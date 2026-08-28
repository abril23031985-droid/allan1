import os
import ctypes

def create_shortcut(target, shortcut_path, icon):
    vbs_path = os.path.join(os.environ['TEMP'], 'create_shortcut.vbs')
    with open(vbs_path, 'w') as f:
        f.write(f'''
Set oWS = WScript.CreateObject("WScript.Shell")
sLinkFile = "{shortcut_path}"
Set oLink = oWS.CreateShortcut(sLinkFile)
oLink.TargetPath = "{target}"
oLink.IconLocation = "{icon}"
oLink.Save
''')
    os.system(f'cscript //nologo "{vbs_path}"')

create_shortcut(r"C:\calcio\Avvia_AI_Betting.bat", r"C:\Users\Alln\Desktop\AI Betting Pro.lnk", r"C:\calcio\icon.ico")
