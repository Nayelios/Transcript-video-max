@echo off
echo Lancement de Whisper Transcripteur...
echo.
echo Veuillez patienter pendant le chargement de l'interface graphique.
echo.
python app.py
if %ERRORLEVEL% neq 0 (
    echo.
    echo Une erreur est survenue lors du lancement.
    echo Veuillez verifier que Python 3.11 est installe et que les dependances sont ajoutes.
    pause
)
