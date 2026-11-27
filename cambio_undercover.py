import random
import tkinter as tk
from tkinter import messagebox
import json
from datetime import datetime

roles = {
    "Collector": "Finish with at least one pair.",
    "Royalist": "Finish with a king and another face card.",
    "Minimalist": "Every card must be worth 4 or fewer points.",
    "Rainbow": "Finish with one card of each suit."
}

def create_deck():
    """Create and shuffle a standard deck of 52 cards."""
    ranks = ["A", "2", "3", "4", "5", "6", "7",
             "8", "9", "10", "J", "Q", "K"]
    suits = ["Hearts", "Diamonds", "Clubs", "Spades"]
    deck = []

    for suit in suits:
        for rank in ranks:
            deck.append((rank, suit))

    random.shuffle(deck)
    return deck

def create_players():
    """Create a dictionary containing four players."""
    players = {}

    for i in range(1, 5):
        players[i] = {
            "name": f"Player {i}",
            "hand": [],
            "role": ""
        }

    return players

def deal_cards(deck, players):
    """Deal four cards to each player."""
    for i in range(4):
        for player in players:
            players[player]["hand"].append(deck.pop())

def assign_roles(players):
    """Randomly assign a unique secret role to each player."""
    role_names = list(roles.keys())
    random.shuffle(role_names)

    for player in players:
        players[player]["role"] = role_names.pop()

def create_discard_pile(deck):
    """Initialize the discard pile with one card."""
    discard_pile = []
    discard_pile.append(deck.pop())
    return discard_pile

def initial_peek(players, player):
    """Return the bottom two cards of a player's hand."""
    return players[player]["hand"][2:4]

def draw_card(deck, discard_pile):
    """Draw a card, refilling the deck if necessary."""
    if len(deck) == 0:
        refill_deck(deck, discard_pile)

    return deck.pop()

def replace_card(players, player, index, drawn_card, discard_pile):
    """Replace a player's selected card and discard the original."""
    old_card = players[player]["hand"][index]
    players[player]["hand"][index] = drawn_card
    discard_pile.append(old_card)

def discard_card(drawn_card, discard_pile):
    """Place the drawn card into the discard pile."""
    discard_pile.append(drawn_card)

def next_player(current_player):
    """Return the number of the next player."""
    if current_player == 4:
        return 1
    else:
        return current_player + 1

def refill_deck(deck, discard_pile):
    """Refill the empty deck using the discard pile."""
    top_card = discard_pile.pop()

    deck.extend(discard_pile)
    discard_pile.clear()

    random.shuffle(deck)
    discard_pile.append(top_card)


def get_ability(card):
    """Determine the special ability associated with a card."""
    rank, suit = card

    if rank in ["7", "8"]:
        return "peek_own"
    elif rank in ["9", "10"]:
        return "peek_opponent"
    elif rank in ["J", "Q"]:
        return "blind_swap"
    elif rank == "K" and suit in ["Clubs", "Spades"]:
        return "peek_swap"
    else:
        return None


def peek_own(players, player, index):
    """Return the selected card from the current player's hand."""
    return players[player]["hand"][index]


def peek_opponent(players, opponent, index):
    """Return the selected card from an opponent's hand."""
    return players[opponent]["hand"][index]


def blind_swap(players, player, own_index, opponent, opponent_index):
    """Exchange two cards without revealing their values."""
    own_card = players[player]["hand"][own_index]
    opponent_card = players[opponent]["hand"][opponent_index]

    players[player]["hand"][own_index] = opponent_card
    players[opponent]["hand"][opponent_index] = own_card


def peek_swap(players, player, own_index, opponent, opponent_index):
    """Return both selected cards before an optional swap."""
    own_card = peek_own(players, player, own_index)
    opponent_card = peek_opponent(players, opponent, opponent_index)

    return own_card, opponent_card

def call_cambio(current_player):
    """Record who called Cambio and initialize the final three turns."""
    cambio_caller = current_player
    final_turns = 3

    return cambio_caller, final_turns


def advance_turn(current_player, cambio_caller, final_turns):
    """Advance the turn and determine whether the game has ended."""
    if cambio_caller is not None:
        final_turns -= 1

        if final_turns == 0:
            return current_player, final_turns, True

    current_player = next_player(current_player)

    return current_player, final_turns, False


def card_value(card):
    """Return the point value of a card."""
    rank, suit = card

    if rank == "A":
        return 1
    elif rank == "J":
        return 11
    elif rank == "Q":
        return 12
    elif rank == "K":
        if suit in ["Hearts", "Diamonds"]:
            return 0
        else:
            return 13
    else:
        return int(rank)


def calculate_scores(players):
    """Calculate the total score of each player's hand."""
    scores = {}

    for player in players:
        total = 0

        for card in players[player]["hand"]:
            total += card_value(card)

        scores[player] = total

    return scores


def determine_winner(scores):
    """Return a list of players with the lowest score."""
    lowest_score = min(scores.values())
    winners = []

    for player in scores:
        if scores[player] == lowest_score:
            winners.append(player)

    return winners


def reveal_roles(players):
    """Return a dictionary containing each player's secret role."""
    revealed_roles = {}

    for player in players:
        revealed_roles[player] = players[player]["role"]

    return revealed_roles


def display_results(players):
    """Display final scores, secret roles, and the winner."""
    scores = calculate_scores(players)
    winners = determine_winner(scores)
    revealed_roles = reveal_roles(players)

    print("\nFINAL RESULTS")

    for player in players:
        print(f"\n{players[player]['name']}")
        print(f"Score: {scores[player]}")
        print(f"Secret role: {revealed_roles[player]}")

    print("\nWinner(s):")

    for winner in winners:
        print(f"{players[winner]['name']} with {scores[winner]} points!")

def clear_window():
    """Remove all widgets from the current window."""
    for widget in root.winfo_children():
        widget.destroy()


def show_menu():
    """Display the main menu."""
    clear_window()

    tk.Label(
        root,
        text="CAMBIO",
        font=("Georgia", 48, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=(80, 0))

    tk.Label(
        root,
        text="U N D E R C O V E R",
        font=("Arial", 18),
        bg="#123D2D",
        fg="white"
    ).pack(pady=(0, 40))

    buttons = {
        "Start Game": start_game,
        "Instructions": show_instructions,
        "Game History": show_history,
        "Quit": root.destroy
    }

    for name, command in buttons.items():
        tk.Button(
            root,
            text=name,
            command=command,
            font=("Arial", 16, "bold"),
            width=22,
            height=2,
            bg="#E8C872",
            fg="#123D2D",
            cursor="hand2"
        ).pack(pady=8)

def show_initial_privacy(player):
    """Display a privacy screen before revealing initial cards."""
    clear_window()

    tk.Label(
        root,
        text=f"PLAYER {player}",
        font=("Georgia", 40, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=(150, 20))

    tk.Label(
        root,
        text="Everyone else must look away!",
        font=("Arial", 20),
        bg="#123D2D",
        fg="white"
    ).pack(pady=20)

    tk.Button(
        root,
        text="I'm Ready",
        command=lambda: show_initial_cards(player),
        font=("Arial", 16, "bold"),
        bg="#E8C872",
        fg="#123D2D",
        width=20
    ).pack(pady=30)

def format_card(card):
    """Convert a card tuple into a rank and suit symbol."""
    rank, suit = card

    symbols = {
        "Hearts": "♥",
        "Diamonds": "♦",
        "Clubs": "♣",
        "Spades": "♠"
    }

    return f"{rank}{symbols[suit]}"

def show_initial_cards(player):
    """Reveal a player's bottom two cards and secret role."""
    clear_window()

    tk.Label(
        root,
        text=f"PLAYER {player}",
        font=("Georgia", 32, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=30)

    role = players[player]["role"]

    tk.Label(
        root,
        text=f"Secret Role: {role}",
        font=("Arial", 24, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=10)

    tk.Label(
        root,
        text=roles[role],
        font=("Arial", 16),
        bg="#123D2D",
        fg="white"
    ).pack(pady=10)

    tk.Label(
        root,
        text="Memorize your bottom two cards!",
        font=("Arial", 18),
        bg="#123D2D",
        fg="white"
    ).pack(pady=20)

    card_frame = tk.Frame(root, bg="#123D2D")
    card_frame.pack(pady=20)

    for index in range(4):
        card = players[player]["hand"][index]

        if index in [2, 3]:
            card_text = format_card(card)

            if card[1] in ["Hearts", "Diamonds"]:
                color = "red"
            else:
                color = "black"
        else:
            card_text = "?"
            color = "white"

        tk.Label(
            card_frame,
            text=card_text,
            font=("Arial", 28, "bold"),
            width=5,
            height=4,
            bg="#FFFDF5" if index in [2, 3] else "#244B76",
            fg=color,
            relief="raised",
            bd=3
        ).grid(row=index // 2, column=index % 2, padx=10, pady=10)

    tk.Button(
        root,
        text="Hide Cards and Continue",
        command=lambda: finish_initial_peek(player),
        font=("Arial", 14, "bold"),
        bg="#E8C872",
        fg="#123D2D"
    ).pack(pady=20)

def finish_initial_peek(player):
    """Advance initial peeking or begin the game."""
    if player < 4:
        show_initial_privacy(player + 1)
    else:
        show_turn_privacy()

def show_drawn_card():
    """Display the drawn card and available actions."""
    frame = tk.Frame(root, bg="#123D2D")
    frame.pack(pady=5)

    tk.Label(
        frame,
        text=f"Drawn Card: {format_card(drawn_card)}",
        font=("Arial", 20, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=5)

    tk.Label(
        frame,
        text="Select one of your cards to replace it, or discard.",
        font=("Arial", 12),
        bg="#123D2D",
        fg="white"
    ).pack()

    tk.Button(
        frame,
        text="Discard Drawn Card",
        command=handle_discard,
        font=("Arial", 12, "bold"),
        bg="#E8C872",
        fg="#123D2D"
    ).pack(pady=5)

def show_game_board():
    """Display the main Cambio game board."""
    clear_window()

    tk.Label(
        root,
        text=f"PLAYER {current_player}'S TURN",
        font=("Georgia", 26, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=10)

    if cambio_caller is not None:
        tk.Label(
            root,
            text=f"CAMBIO CALLED! Final turns remaining: {final_turns}",
            font=("Arial", 14, "bold"),
            bg="#123D2D",
            fg="#E8C872"
        ).pack()

    board = tk.Frame(root, bg="#123D2D")
    board.pack(pady=5)

    display_player(board, 3, 0, 1)
    display_player(board, 2, 1, 0)
    display_player(board, 4, 1, 2)
    display_player(board, 1, 2, 1)

    center = tk.Frame(board, bg="#123D2D")
    center.grid(row=1, column=1, padx=20)

    tk.Button(
        center,
        text="?",
        font=("Arial", 28, "bold"),
        width=5,
        height=3,
        bg="#244B76",
        fg="white",
        command=handle_draw,
        state="normal" if drawn_card is None and active_ability is None else "disabled"
    ).grid(row=0, column=0, padx=10)

    top_card = discard_pile[-1]

    if top_card[1] in ["Hearts", "Diamonds"]:
        color = "red"
    else:
        color = "black"

    tk.Label(
        center,
        text=format_card(top_card),
        font=("Arial", 28, "bold"),
        width=5,
        height=3,
        bg="#FFFDF5",
        fg=color,
        relief="raised",
        bd=3
    ).grid(row=0, column=1, padx=10)

    tk.Label(
        center,
        text=f"Draw Pile ({len(deck)})",
        bg="#123D2D",
        fg="white"
    ).grid(row=1, column=0)

    tk.Label(
        center,
        text="Discard Pile",
        bg="#123D2D",
        fg="white"
    ).grid(row=1, column=1)

    tk.Button(
        center,
        text="Draw Card",
        command=handle_draw,
        font=("Arial", 12, "bold"),
        bg="#E8C872",
        fg="#123D2D",
        state="normal" if drawn_card is None and active_ability is None else "disabled"
    ).grid(row=2, column=0, pady=15)

    tk.Button(
        center,
        text="Call Cambio",
        command=handle_cambio,
        font=("Arial", 12, "bold"),
        bg="#E8C872",
        fg="#123D2D",
        state="normal" if (
    cambio_caller is None
    and drawn_card is None
    and active_ability is None
) else "disabled"
    ).grid(row=2, column=1, pady=15)

    if drawn_card is not None:
        show_drawn_card()

    if active_ability is not None:
        show_ability_instructions()

def handle_discard():
    """Discard the drawn card and activate its special ability."""
    global drawn_card, active_ability, selected_card

    if drawn_card is None:
        return

    active_ability = get_ability(drawn_card)

    discard_card(drawn_card, discard_pile)
    drawn_card = None
    selected_card = None

    if active_ability is None:
        finish_turn()
    else:
        show_game_board()

def finish_turn():
    """Complete the current turn and advance the game."""
    global current_player, final_turns, game_over

    current_player, final_turns, game_over = advance_turn(
        current_player, cambio_caller, final_turns
    )

    if game_over:
        save_history()
        show_results()
    else:
        show_turn_privacy()

def show_turn_privacy():
    """Display a privacy screen between player turns."""
    clear_window()

    tk.Label(
        root,
        text=f"PLAYER {current_player}",
        font=("Georgia", 40, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=(150, 20))

    tk.Label(
        root,
        text="Everyone else must look away!",
        font=("Arial", 20),
        bg="#123D2D",
        fg="white"
    ).pack(pady=20)

    tk.Button(
        root,
        text="Begin Turn",
        command=show_game_board,
        font=("Arial", 16, "bold"),
        bg="#E8C872",
        fg="#123D2D",
        width=20
    ).pack(pady=30)

def handle_ability(player, index):
    """Perform the currently active special ability."""
    if active_ability == "peek_own":
        if player != current_player:
            messagebox.showwarning(
                "Invalid Selection",
                "Select one of your own cards."
            )
            return

        card = peek_own(players, player, index)
        messagebox.showinfo("Your Card", format_card(card))
        finish_ability()

    elif active_ability == "peek_opponent":
        if player == current_player:
            messagebox.showwarning(
                "Invalid Selection",
                "Select an opponent's card."
            )
            return

        card = peek_opponent(players, player, index)
        messagebox.showinfo("Opponent's Card", format_card(card))
        finish_ability()

    elif active_ability in ["blind_swap", "peek_swap"]:
        handle_swap(player, index)

def handle_swap(player, index):
    """Select two cards and perform the appropriate swap."""
    global selected_card

    if selected_card is None:
        if player != current_player:
            messagebox.showwarning(
                "Invalid Selection",
                "Select one of your own cards first."
            )
            return

        selected_card = index
        show_game_board()
        return

    if player == current_player:
        messagebox.showwarning(
            "Invalid Selection",
            "Now select an opponent's card."
        )
        return

    if active_ability == "blind_swap":
        blind_swap(
            players, current_player, selected_card, player, index
        )

        messagebox.showinfo(
            "Blind Swap",
            "The selected cards have been exchanged!"
        )

    elif active_ability == "peek_swap":
        own_card, opponent_card = peek_swap(
            players, current_player, selected_card, player, index
        )

        choice = messagebox.askyesno(
            "Peek and Swap",
            f"Your card: {format_card(own_card)}\n"
            f"Opponent's card: {format_card(opponent_card)}\n\n"
            "Would you like to swap these cards?"
        )

        if choice:
            blind_swap(
                players, current_player, selected_card, player, index
            )

    finish_ability()

def finish_ability():
    """Clear the active ability and complete the player's turn."""
    global active_ability, selected_card

    active_ability = None
    selected_card = None

    finish_turn()

def select_card(player, index):
    """Handle card replacement or special ability selection."""
    global drawn_card

    if active_ability is not None:
        handle_ability(player, index)
        return

    if drawn_card is None:
        messagebox.showwarning(
            "Invalid Action",
            "You must draw a card first."
        )
        return

    if player != current_player:
        messagebox.showwarning(
            "Invalid Action",
            "You can only replace your own cards."
        )
        return

    replace_card(
        players, player, index, drawn_card, discard_pile
    )

    drawn_card = None
    finish_turn()

def handle_draw():
    """Draw a card and display it to the current player."""
    global drawn_card

    if drawn_card is not None or active_ability is not None:
        return

    drawn_card = draw_card(deck, discard_pile)
    show_game_board()

def handle_cambio():
    """Allow the current player to call Cambio."""
    global cambio_caller, final_turns, current_player

    if cambio_caller is not None:
        return

    if drawn_card is not None or active_ability is not None:
        return

    confirm = messagebox.askyesno(
        "Call Cambio",
        "Are you sure you want to call Cambio?\n"
        "Every other player will receive one final turn."
    )

    if confirm:
        cambio_caller, final_turns = call_cambio(current_player)

        current_player = next_player(current_player)

        show_turn_privacy()

def start_game():
    """Initialize a new game and all game variables."""
    global deck, players, discard_pile
    global current_player, cambio_caller, final_turns
    global game_over, drawn_card
    global active_ability, selected_card

    deck = create_deck()
    players = create_players()

    deal_cards(deck, players)
    assign_roles(players)

    discard_pile = create_discard_pile(deck)

    current_player = 1
    cambio_caller = None
    final_turns = 0
    game_over = False
    drawn_card = None
    active_ability = None
    selected_card = None

    show_initial_privacy(1)


def show_instructions():
    """Display the game rules and instructions."""
    clear_window()

    tk.Label(
        root,
        text="HOW TO PLAY",
        font=("Georgia", 32, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=20)

    instructions = """
OBJECTIVE
Finish the game with the lowest total card value.

GAME SETUP
Each player receives four face-down cards and a secret role.
At the beginning, each player may look at their bottom two cards.

YOUR TURN
Draw a card from the deck. You may either:
1. Replace one of your four cards with the drawn card.
2. Discard the drawn card and activate its ability, if applicable.

SPECIAL CARD ABILITIES
7 or 8: Peek at one of your own cards.
9 or 10: Peek at one opponent's card.
Jack or Queen: Blindly swap your card with an opponent's card.
Black King: Peek at your card and an opponent's card, then optionally swap.

CALLING CAMBIO
At the beginning of your turn, you may call Cambio instead of drawing.
All other players receive one final turn before the game ends.

SCORING
Ace = 1 | Cards 2-10 = Face value | Jack = 11 | Queen = 12
Black King = 13 | Red King = 0

SECRET ROLES
Each player receives a unique secret objective.
Roles are revealed at the end but do not affect scoring.
"""

    tk.Label(
        root,
        text=instructions,
        font=("Arial", 12),
        bg="#123D2D",
        fg="white",
        justify="left"
    ).pack()

    tk.Button(
        root,
        text="Back to Main Menu",
        command=show_menu,
        font=("Arial", 14, "bold"),
        bg="#E8C872",
        fg="#123D2D",
        width=22,
        cursor="hand2"
    ).pack(pady=15)


def show_history():
    """Display all previously completed games."""
    clear_window()

    history = load_history()

    tk.Label(
        root,
        text="GAME HISTORY",
        font=("Georgia", 36, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=20)

    frame = tk.Frame(root, bg="#123D2D")
    frame.pack(padx=30, pady=10, fill="both", expand=True)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    history_text = tk.Text(
        frame,
        font=("Consolas", 14),
        bg="#194E38",
        fg="white",
        padx=20,
        pady=20,
        wrap="word",
        yscrollcommand=scrollbar.set
    )

    history_text.pack(side="left", fill="both", expand=True)
    scrollbar.config(command=history_text.yview)

    if history is None:
        history_text.insert("end", "Unable to load game history.")

    elif len(history) == 0:
        history_text.insert("end", "No completed games yet.")

    else:
        for index in range(len(history) - 1, -1, -1):
            game = history[index]

            history_text.insert("end", f"GAME {index + 1}\n")
            history_text.insert("end", f"Date: {game['date']}\n")
            history_text.insert(
                "end",
                f"Winner(s): {', '.join(game['winners'])}\n\n"
            )

            for player in game["players"]:
                history_text.insert(
                    "end",
                    f"{player['name']} | "
                    f"Score: {player['score']} | "
                    f"Role: {player['role']}\n"
                )

            history_text.insert("end", "\n" + "-" * 45 + "\n\n")

    history_text.config(state="disabled")

    tk.Button(
        root,
        text="Back to Main Menu",
        command=show_menu,
        font=("Arial", 14, "bold"),
        bg="#E8C872",
        fg="#123D2D",
        width=22
    ).pack(pady=15)

def show_ability_instructions():
    """Display instructions for the currently active ability."""
    instructions = {
        "peek_own": "Select one of your own cards to peek at.",
        "peek_opponent": "Select an opponent's card to peek at.",
        "blind_swap": "Select one of your own cards to swap.",
        "peek_swap": "Select one of your own cards to reveal."
    }

    text = instructions[active_ability]

    if selected_card is not None:
        text = "Now select an opponent's card."

    tk.Label(
        root,
        text=text,
        font=("Arial", 14, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=10)

def display_player_results(parent, player, scores, winners):
    """Display an individual player's final results."""

    frame = tk.Frame(
        parent,
        bg="#123D2D",
        highlightbackground="#E8C872" if player in winners else "#47705E",
        highlightthickness=2
    )

    frame.pack(fill="x", pady=5, padx=10)

    tk.Label(
        frame,
        text=players[player]["name"],
        font=("Arial", 16, "bold"),
        bg="#123D2D",
        fg="#E8C872",
        width=10
    ).grid(row=0, column=0, padx=10)

    for index in range(4):
        card = players[player]["hand"][index]

        if card[1] in ["Hearts", "Diamonds"]:
            color = "red"
        else:
            color = "black"

        tk.Label(
            frame,
            text=format_card(card),
            font=("Arial", 20, "bold"),
            width=4,
            height=2,
            bg="#FFFDF5",
            fg=color
        ).grid(row=0, column=index + 1, padx=5, pady=8)

    tk.Label(
        frame,
        text=f"Score: {scores[player]}",
        font=("Arial", 14, "bold"),
        bg="#123D2D",
        fg="white",
        width=10
    ).grid(row=0, column=5, padx=10)

    tk.Label(
        frame,
        text=players[player]["role"],
        font=("Arial", 14),
        bg="#123D2D",
        fg="#E8C872",
        width=12
    ).grid(row=0, column=6, padx=10)

def show_results():
    """Display final cards, scores, secret roles, and winners."""
    clear_window()

    scores = calculate_scores(players)
    winners = determine_winner(scores)

    tk.Label(
        root,
        text="FINAL RESULTS",
        font=("Georgia", 36, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=20)

    winner_names = []

    for winner in winners:
        winner_names.append(players[winner]["name"])

    tk.Label(
        root,
        text=f"Winner: {', '.join(winner_names)}",
        font=("Arial", 24, "bold"),
        bg="#123D2D",
        fg="#E8C872"
    ).pack(pady=10)

    tk.Label(
        root,
        text=f"Winning Score: {min(scores.values())}",
        font=("Arial", 18),
        bg="#123D2D",
        fg="white"
    ).pack(pady=5)

    results_frame = tk.Frame(root, bg="#123D2D")
    results_frame.pack(pady=20)

    for player in sorted(scores, key=scores.get):
        display_player_results(
            results_frame, player, scores, winners
        )

    tk.Button(
        root,
        text="Play Again",
        command=start_game,
        font=("Arial", 14, "bold"),
        bg="#E8C872",
        fg="#123D2D",
        width=20
    ).pack(pady=5)

    tk.Button(
        root,
        text="Main Menu",
        command=show_menu,
        font=("Arial", 14, "bold"),
        bg="#E8C872",
        fg="#123D2D",
        width=20
    ).pack(pady=5)

root = tk.Tk()
root.title("Cambio: Undercover")
root.geometry("1000x750")
root.configure(bg="#123D2D")

def display_player(parent, player, row, column):
    """Display a player's four face-down cards."""
    if player == current_player:
        border_color = "#E8C872"
    else:
        border_color = "#123D2D"

    frame = tk.Frame(
        parent,
        bg="#123D2D",
        highlightbackground=border_color,
        highlightthickness=2
    )

    frame.grid(row=row, column=column, padx=20, pady=10)

    tk.Label(
        frame,
        text=players[player]["name"],
        font=("Arial", 16, "bold"),
        bg="#123D2D",
        fg="white"
    ).pack(pady=5)

    card_frame = tk.Frame(frame, bg="#123D2D")
    card_frame.pack()

    for index in range(4):
        tk.Button(
            card_frame,
            text="?",
            font=("Arial", 20, "bold"),
            width=4,
            height=2,
            bg="#244B76",
            fg="white",
            command=lambda p=player, i=index: select_card(p, i)
        ).grid(
            row=index // 2,
            column=index % 2,
            padx=4,
            pady=4
        )


def load_history():
    """Read previous game results from the history file."""
    try:
        with open("game_history.json", "r") as file:
            history = json.load(file)

        return history

    except FileNotFoundError:
        return []

    except (json.JSONDecodeError, OSError):
        messagebox.showwarning(
            "File Error",
            "Unable to read game history."
        )
        return None

def save_history():
    """Save the completed game's results to a JSON file."""
    scores = calculate_scores(players)
    winners = determine_winner(scores)

    history = load_history()

    if history is None:
        return

    game = {
        "date": datetime.now().strftime("%m/%d/%Y %I:%M %p"),
        "players": [],
        "winners": []
    }

    for player in players:
        game["players"].append({
            "name": players[player]["name"],
            "score": scores[player],
            "role": players[player]["role"]
        })

    for winner in winners:
        game["winners"].append(players[winner]["name"])

    history.append(game)

    try:
        with open("game_history.json", "w") as file:
            json.dump(history, file, indent=4)

    except OSError:
        messagebox.showwarning(
            "File Error",
            "Unable to save game history."
        )

show_menu()
root.mainloop()