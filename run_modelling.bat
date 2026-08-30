@echo off
if "%~1"=="" ( echo Usage: run_modelling.bat ^<PATH_TO_ANALYTIC_DATASET.csv^> [output_dir] & exit /b 2 )
set OUT=%~2
if "%OUT%"=="" set OUT=outputs\reproduced
python src\run_modelling.py --data "%~1" --config config\modelling_config.json --out "%OUT%"
