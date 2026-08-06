from app.voice.listener import listener

while True:

    text = listener.listen()

    print("\nResult :", text)

    if text == "stop":
        break