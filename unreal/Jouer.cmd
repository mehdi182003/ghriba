@echo off
rem Plays the game without the editor. Close the Unreal editor first: this laptop has not enough memory for both.
rem Keep this file in plain ASCII with Windows line ends: cmd.exe misreads it otherwise and nothing starts.
setlocal
set "MOTEUR=%ProgramFiles%\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%MOTEUR%" (
  echo Unreal 5.8 est introuvable : "%MOTEUR%"
  pause
  exit /b 1
)
tasklist /fi "imagename eq UnrealEditor.exe" | find /i "UnrealEditor.exe" >nul
if not errorlevel 1 (
  echo Ferme d'abord Unreal : ce PC manque de RAM pour l'ouvrir deux fois.
  pause
  exit /b 1
)
echo GHRIBA se lance. Au premier lancement, compte plusieurs minutes.
start "" "%MOTEUR%" "%~dp0Ghriba\Ghriba.uproject" /Game/Maison/Maison -game -fullscreen -resx=1920 -resy=1080 -culture=en -nosplash -ExecCmds="DisableAllScreenMessages"
