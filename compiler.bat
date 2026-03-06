@echo off
echo ===========================================
echo   Compilation de Whisper Transcripteur     
echo ===========================================
echo.
echo Cette operation va compiler l'application en un executable autonome (.exe).
echo Assurez-vous d'avoir installe les dependances au prealable.
echo.
pause

echo.
echo Compilation en cours via PyInstaller...
pyinstaller --noconfirm --onedir --windowed --name "WhisperTranscripteur" app.py

if %ERRORLEVEL% equ 0 (
    echo.
    echo Compilation terminee avec succes ! 
    echo Votre executable "WhisperTranscripteur.exe" se trouve dans le sous-dossier "dist\WhisperTranscripteur".
) else (
    echo.
    echo Une erreur est survenue pendant la compilation. Verifiez les logs.
)
pause
