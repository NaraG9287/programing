"""개발용 서버 실행 파일."""

import os
from threading import Timer
import webbrowser

from app import create_app

app = create_app()


if __name__ == "__main__":
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        browser_timer = Timer(1, webbrowser.open, args=("http://127.0.0.1:8080",))
        browser_timer.daemon = True
        browser_timer.start()
    app.run(host="127.0.0.1", port=8080)