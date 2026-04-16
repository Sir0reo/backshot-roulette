import random
import time

class BuckshotGame:
    def __init__(self):
        # Initialize logging first
        self.logs = []
        
        # Game state
        self.items_list = ['Saw', "Glass", "Can", "Handcuff", "Cigar"]
        self.p1_items = []
        self.p2_items = []
        self.p1_health = 0
        self.p2_health = 0
        self.max_health = 0
        self.round = 1
        self.shell = []
        self.live_count = 0
        self.blank_count = 0
        self.turn = 1  # 1 for Player 1, 2 for Player 2
        self.handcuffed = 0
        self.saw_active = False
        self.game_over = False
        self.winner = None
        self.pending_round_start = False  # Flag for delayed round start

    def log(self, message):
        """Add a message to the game log"""
        self.logs.append(message)
    
    def start_game(self):
        """Initialize a new game and start first round"""
        # Clear previous game state
        self.logs = []
        self.p1_items = []
        self.p2_items = []
        
        self.p1_health = 4
        self.p2_health = 4
        self.max_health = 4
        self.game_over = False
        self.winner = None
        self.round = 1
        self.handcuffed = 0
        self.saw_active = False
        self.pending_round_start = False
        
        # Random turn for first round
        if random.randint(1, 2) == 1:
            self.turn = 1
        else:
            self.turn = 2
        
        self.start_round()
    
    def start_round(self):
        """Start a new round by loading shells and distributing items"""
        # Load shells
        self.live_count = random.randint(1, 4)
        self.blank_count = random.randint(2, 4)
        self.shell = ["live"] * self.live_count + ["blank"] * self.blank_count
        random.shuffle(self.shell)
        
        self.log(f"Round {self.round} Started")
        self.log(f"Bullets loaded: {self.live_count} Live, {self.blank_count} Blank")
        
        # Distribute items
        self.distribute_items(self.p1_items)
        self.distribute_items(self.p2_items)
        
        self.log(f"Player {self.turn}'s turn")
        self.pending_round_start = False  # Clear the pending flag
    
    def distribute_items(self, player_items):
        count = 0
        while len(player_items) < 8 and count < 4: # Give up to 4 items, max 8
            item = random.choice(self.items_list)
            player_items.append(item)
            count += 1

    def get_state(self):
        return {
            "p1_health": self.p1_health,
            "p2_health": self.p2_health,
            "p1_items": self.p1_items,
            "p2_items": self.p2_items,
            "round": self.round,
            "shell_count": len(self.shell),
            "live_count": self.live_count,   # Only for display at start of round
            "blank_count": self.blank_count, # Only for display at start of round
            "turn": self.turn,
            "game_over": self.game_over,
            "winner": self.winner,
            "pending_round_start": self.pending_round_start,
            "logs": self.logs[-10:] # Return last 10 logs
        }

    def use_item(self, player, item_name):
        if self.game_over: return {"success": False, "message": "Game Over"}
        if self.turn != player: return {"success": False, "message": "Not your turn"}
        
        items = self.p1_items if player == 1 else self.p2_items
        
        if item_name not in items:
            return {"success": False, "message": "Item not found"}

        items.remove(item_name)
        self.log(f"Player {player} used {item_name}")

        if item_name == 'Saw':
            self.saw_active = True
            self.log("Saw used: Next shot deals double damage")
        elif item_name == 'Glass':
            if self.shell:
                self.log(f"Glass used: The shell in the chamber is {self.shell[0]}")
        elif item_name == 'Can':
            if self.shell:
                ejected = self.shell.pop(0)
                self.log(f"Can used: Ejected {ejected} shell")
        elif item_name == 'Handcuff':
            self.handcuffed = 1
            self.log("Handcuff used: Opponent skips next turn")
        elif item_name == 'Cigar':
            if player == 1:
                if self.p1_health < self.max_health:
                    self.p1_health += 1
                    self.log("Cigar used: +1 Health")
                else:
                    self.log("Cigar used: Max health already")
            else:
                if self.p2_health < self.max_health:
                    self.p2_health += 1
                    self.log("Cigar used: +1 Health")
                else:
                    self.log("Cigar used: Max health already")
        
        return {"success": True, "state": self.get_state()}

    def shoot(self, player, target):
        if self.game_over: return {"success": False, "message": "Game Over"}
        if self.turn != player: return {"success": False, "message": "Not your turn"}
        if not self.shell: return {"success": False, "message": "No shells loaded"}

        current_shell = self.shell.pop(0)
        damage = 2 if self.saw_active else 1
        self.saw_active = False # Reset saw after shot

        self.log(f"Player {player} shoots Player {target}")

        if current_shell == "live":
            self.log("BANG! It was LIVE.")
            if target == 1:
                self.p1_health -= damage
            else:
                self.p2_health -= damage
        else:
            self.log("CLICK. It was BLANK.")

        # Check death
        if self.p1_health <= 0:
            self.game_over = True
            self.winner = 2
            self.log("Player 1 died. Player 2 Wins!")
            return {"success": True, "state": self.get_state()}
        if self.p2_health <= 0:
            self.game_over = True
            self.winner = 1
            self.log("Player 2 died. Player 1 Wins!")
            return {"success": True, "state": self.get_state()}

        # Turn logic
        # If you shoot yourself and it's blank, you keep turn (unless handcuffed?)
        # Original rules: "If you shoot yourself and it's blank, you go again"
        # Let's implement that.
        
        next_turn = 1 if self.turn == 2 else 2

        if player == target and current_shell == "blank":
            next_turn = player # Keep turn
            self.log("Shooter shot themselves with blank. Turn retained.")
        
        # Handle Handcuff
        if self.handcuffed > 0:
            if next_turn != player: # If turn was supposed to switch
                self.log("Player is handcuffed. Turn retained.")
                next_turn = player # Keep turn
                self.handcuffed = 0 # Consume handcuff
        
        self.turn = next_turn

        # Check if shells are empty - mark for delayed round start
        if not self.shell:
            self.pending_round_start = True
            self.log("All shells fired! Next round starting...")
            time.sleep(2)

        return {"success": True, "state": self.get_state()}
