@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "BLENDER="
for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender 5*") do if exist "%%D\blender.exe" set "BLENDER=%%D\blender.exe"
if not defined BLENDER echo Blender 5 introuvable dans Program Files. Installe-le depuis blender.org puis relance. & pause & exit /b 1
set "LISTE=%*"
if "%LISTE%"=="" set "LISTE=1 2 3 4 5"
for %%N in (%LISTE%) do (
  echo === Pub %%N : images 3D ===
  "%BLENDER%" -b --factory-startup --python 3_rendu.py -- %%N --moteur eevee
  echo === Pub %%N : montage ===
  "%BLENDER%" -b --factory-startup --python 4_montage.py -- %%N
)
echo Termine. Les videos sont dans 01-pubs\videos
pause
