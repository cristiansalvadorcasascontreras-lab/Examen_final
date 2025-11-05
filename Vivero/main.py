# main.py
from controlador import Controller

def main():
    app = Controller()
    try:
        app.run()
    finally:
        app.close()

if __name__ == "__main__":
    main()
