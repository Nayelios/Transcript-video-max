@echo off
echo ===========================================
echo   Installation de Whisper Transcripteur    
echo ===========================================
echo.
echo Cette operation va installer toutes les dependances Python necessaires.
echo Appuyez sur une touche pour continuer...
pause > nul

echo.
echo Installation des dependances en cours (cela peut prendre quelques minutes pour PyTorch)...
pip install -r requirements.txt

if %ERRORLEVEL% equ 0 (
    echo.
    echo Installation terminee avec succes !
    echo Vos pouvez maintenant utiliser "lancer.bat" pour demarrer l'application.
) else (
    echo.
    echo Erreur lors de l'installation. Veuillez verifier votre connexion web et votre installation Python.
)
pause
