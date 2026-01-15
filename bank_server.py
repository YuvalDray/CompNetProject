#this project has been made by:
#Yuval Dray ID: 314827627
#Sagiv Yahav ID:322807033
#Amit Bar David ID:324073972
import socket
import threading

# --- Server Configuration ---
HOST = '127.0.0.1'
PORT = 7777

# In-memory database: { "username": {"socket": sock_obj, "balance": float} }
bank_database = {}
# Lock object for thread-safe access
data_lock = threading.Lock()


def handle_client(client_socket, addr):
    """Handles the lifecycle of a connected client."""
    username = None
    try:
        # Step 1: Registration
        username = client_socket.recv(1024).decode('utf-8').strip()

        with data_lock:
            if not username or username in bank_database:
                client_socket.send("REJECTED: Name taken or invalid.".encode('utf-8'))
                client_socket.close()
                return

            bank_database[username] = {"socket": client_socket, "balance": 0.0}
            print(f"[BANK] New Account: {username} from {addr}")
            client_socket.send(f"SUCCESS: Account {username} created.".encode('utf-8'))

        # Step 2: Main Loop
        while True:
            # If the client closes the window, recv() will trigger an exception
            data = client_socket.recv(1024).decode('utf-8')
            if not data:
                break

            parts = data.split()
            if not parts: continue
            command = parts[0].upper()

            try:
                if command == "BALANCE":
                    current_bal = bank_database[username]["balance"]
                    client_socket.send(f"Your current balance is: ${current_bal}".encode('utf-8'))

                elif command == "DEPOSIT" and len(parts) > 1:
                    amount = float(parts[1])
                    if amount <= 0:
                        client_socket.send("ERROR: Deposit amount must be positive.".encode('utf-8'))
                    else:
                        with data_lock:
                            bank_database[username]["balance"] += amount
                        client_socket.send(f"Deposited ${amount} successfully.".encode('utf-8'))

                elif command == "WITHDRAW" and len(parts) > 1:
                    amount = float(parts[1])
                    if amount <= 0:
                        client_socket.send("ERROR: Withdrawal amount must be positive.".encode('utf-8'))
                    else:
                        with data_lock:
                            if bank_database[username]["balance"] >= amount:
                                bank_database[username]["balance"] -= amount
                                client_socket.send(f"Withdrew ${amount} successfully.".encode('utf-8'))
                            else:
                                client_socket.send("ERROR: Insufficient funds!".encode('utf-8'))

                elif command == "TRANSFER" and len(parts) > 2:
                    target_user = parts[1]
                    amount = float(parts[2])
                    if amount <= 0:
                        client_socket.send("ERROR: Transfer amount must be positive.".encode('utf-8'))
                    else:
                        with data_lock:
                            if bank_database[username]["balance"] < amount:
                                client_socket.send("ERROR: Insufficient funds.".encode('utf-8'))
                            elif target_user not in bank_database:
                                client_socket.send(f"ERROR: User '{target_user}' not found.".encode('utf-8'))
                            else:
                                bank_database[username]["balance"] -= amount
                                bank_database[target_user]["balance"] += amount
                                client_socket.send(f"SUCCESS: Sent ${amount} to {target_user}.".encode('utf-8'))
                                try:
                                    bank_database[target_user]["socket"].send(
                                        f"\n[NOTIFICATION] Received ${amount} from {username}!".encode('utf-8'))
                                except:
                                    pass

                elif command == "CHAT" and len(parts) > 2:
                    target_user = parts[1]
                    msg = " ".join(parts[2:])
                    with data_lock:
                        if target_user in bank_database:
                            bank_database[target_user]["socket"].send(f"\n[CHAT] {username}: {msg}".encode('utf-8'))
                            client_socket.send(f"Message sent to {target_user}.".encode('utf-8'))
                        else:
                            client_socket.send(f"ERROR: User '{target_user}' is offline.".encode('utf-8'))
                else:
                    client_socket.send("ERROR: Invalid command.".encode('utf-8'))

            except ValueError:
                client_socket.send("ERROR: Numeric amount required.".encode('utf-8'))

    except (ConnectionResetError, ConnectionAbortedError):
        print(f"[DISCONNECT] {username} closed the window abruptly.")
    except Exception as e:
        print(f"[SERVER ERROR] {e}")
    finally:
        # Step 3: Cleanup
        with data_lock:
            if username in bank_database:
                del bank_database[username]
        client_socket.close()
        print(f"[BANK] Session ended for {username}")


def start_bank():
    """Initializes the server with port reuse."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # --- PORT REUSE FIX ---
    # Allows the server to restart immediately on the same port
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server.bind((HOST, PORT))
    server.listen(10)
    print(f"[READY] Bank Server running on {HOST}:{PORT}")

    while True:
        try:
            conn, addr = server.accept()
            threading.Thread(target=handle_client, args=(conn, addr)).start()
        except KeyboardInterrupt:
            print("\n[SERVER] Shutting down...")
            break


if __name__ == "__main__":
    start_bank()