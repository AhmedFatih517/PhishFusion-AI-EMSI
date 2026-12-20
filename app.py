"""Windows launch point for HTML/CSS interface."""
from server import app

if __name__ == '__main__':
    import uvicorn
    import threading
    import webbrowser
    browser_timer = threading.Timer(2.5, lambda: webbrowser.open('http://127.0.0.1:7860/'))
    browser_timer.daemon = True
    browser_timer.start()
    uvicorn.run(app, host='127.0.0.1', port=7860, log_level='info')
