from gui import SignLanguageApp

if __name__ == "__main__":
    app = SignLanguageApp()
    # App will immediately destroy itself if time validation fails in __init__
    try:
        app.mainloop()
    except:
        pass
