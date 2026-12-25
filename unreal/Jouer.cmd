@echo off
rem Plays the game without the editor. Close the Unreal editor first: this laptop has not enough memory for both.
chcp 65001 >nul
setlocal
set "MOTEUR=%ProgramFiles%\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%MOTEUR%" (
  echo Unreal 5.8 est introuvable : "%MOTEUR%"
  pause
  exit /b 1
)
tasklist /fi "imagename eq UnrealEditor.exe" | find /i "UnrealEditor.exe" >nul
if not errorlevel 1 (
  echo Unreal est déjà ouvert. Ferme-le d'abord : le PC n'a pas assez de mémoire pour les deux.
  pause
  exit /b 1
)
echo Le premier lancement peut durer plusieurs minutes.
start "" "%MOTEUR%" "%~dp0Ghriba\Ghriba.uproject" /Game/Maison/Maison -game -fullscreen -resx=1920 -resy=1080 -culture=en -nosplash
