#this project has been made by:
#Yuval Dray ID: 314827627
#Sagiv Yahav ID:322807033
#Amit Bar David ID:324073972
import socket
import threading
import sys

# --- Client Configuration ---
HOST = '127.0.0.1'
PORT = 7777


def receive_updates(sock):
    """Background listener for notifications and chat."""
    while True:
        try:
            message = sock.recv(1024).decode('utf-8')
            if not message:
                break
            print(f"\n{message}\nEnter Command: ", end="")
            sys.stdout.flush()
        except:
            break


def start_customer():
    """Main terminal interface for the customer."""
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client.connect((HOST, PORT))

        # Registration
        username = input("Enter your unique name: ")
        client.send(username.encode('utf-8'))

        response = client.recv(1024).decode('utf-8')
        print(response)
        if "REJECTED" in response:
            return

        # Start async listener (daemon ensures it dies when main thread dies)
        threading.Thread(target=receive_updates, args=(client,), daemon=True).start()

        print("\nCommands: BALANCE | DEPOSIT | WITHDRAW | TRANSFER | CHAT | EXIT")

        while True:
            cmd = input("Enter Command: ")
            if not cmd: continue
            if cmd.upper() == "EXIT":
                break
            client.send(cmd.encode('utf-8'))

    except (ConnectionResetError, KeyboardInterrupt, EOFError):
        print("\n[INFO] Closing connection...")
    except Exception as e:
        print(f"\n[ERROR] {e}")
    finally:
        # --- CLEANUP FIX ---
        client.close()
        print("Disconnected.")


if __name__ == "__main__":
    start_customer()