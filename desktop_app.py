import webview
import threading
from kitchen_ai_web.app import app

def run_flask():
    app.run(debug=False, use_reloader=False)

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    webview.create_window("MyKitchen", "http://127.0.0.1:5000")
    webview.start()