Set sh = CreateObject("WScript.Shell")
d = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = d
sh.Run """" & d & "\venv\Scripts\pythonw.exe"" """ & d & "\avvia_jarvis.pyw""", 0, False
