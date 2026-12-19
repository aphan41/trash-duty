roommates = ["Gordan", "Edin", "Andy", "Tony", "Aiden", "Juan"]

current_index = 0

while True:
    print("Current turn:", roommates[current_index])

    action = input("Enter full, done, or quit: ")

    if action == "full":
        print("Notify:", roommates[current_index])

    elif action == "done":
        current_index = (current_index + 1) % len(roommates)

    elif action == "quit":
        break

    else:
        print("Invalid command")