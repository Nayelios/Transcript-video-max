import sys
import threading
import time
import os

from app import ApplicationWhisper

def close_app(app):
    time.sleep(2)
    print("Fermeture automatique pour le test...")
    app.quit()

if __name__ == '__main__':
    try:
        app = ApplicationWhisper()
        threading.Thread(target=close_app, args=(app,), daemon=True).start()
        app.mainloop()
        print("SUCCESS_INIT")
    except Exception as e:
        print(f"FAILED: {e}")
        sys.exit(1)
