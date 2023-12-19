from copy import deepcopy
import random

class PallanguzhiBoard:
    def __init__(self):
        self.rows = 2
        self.columns = 7
        self.n_pits = self.rows * self.columns
        self.pits = [[5 for _ in range(self.columns)] for _ in range(self.rows)]  
        self.scores = [0, 0]
    
    def export_state(self):
        pits_copy = deepcopy(self.pits)
        scores_copy = deepcopy(self.scores)
        return pits_copy, scores_copy
    
    def import_state(self, pits, scores):
        self.pits = deepcopy(pits)
        self.scores = deepcopy(scores)

    def display_board(self):
        # for row in self.pits:
        #     print(row)
        print(self.pits[0])
        print(self.pits[1][::-1])
        print(f"Scores: {self.scores}")
        print("-----------")

    def is_valid_move(self, player, pit_index):
        # return self.pits[player][pit_index] >= 5
        return self.pits[player][pit_index] != 'X' and self.pits[player][pit_index] > 0

    # def make_move(self, player, pit_index):
    #     seeds = self.pits[player][pit_index]
    #     self.pits[player][pit_index] = 0

    #     while seeds > 0:
    #         pit_index = (pit_index + 1) % self.columns
    #         if pit_index == 0 and player == 1:
    #             continue  # Skip the opponent's scoring pit
    #         self.pits[player][pit_index] += 1
    #         seeds -= 1

    #     # Check for capturing condition
    #     if self.pits[player][pit_index] == 4:
    #         self.scores[player] += 4
    #         self.pits[player][pit_index] = 0

    def ptog(self, player, pit_index):
        global_index = player * self.columns + pit_index
        return global_index
    
    def gtop(self, global_index):
        player = global_index // self.columns
        pit_index = global_index % self.columns
        return player, pit_index
    
    def make_move(self, player, pit_index):
        curr_player = player

        seeds = self.pits[player][pit_index]
        self.pits[player][pit_index] = 0

        global_index = self.ptog(player, pit_index)

        while seeds > 0:
            global_index = (global_index + 1) % self.n_pits

            ## the player to whom the current pit belongs to
            player, pit_index = self.gtop(global_index)

            ## if the pit has been popped
            if self.pits[player][pit_index] == 'X':
                continue

            ## add a seed to the pit
            self.pits[player][pit_index] += 1
            seeds -= 1
        
            ## Check for capturing condition
            if self.pits[player][pit_index] == 4:
                self.scores[player] += 4
                # self.scores[curr_player] += 4
                self.pits[player][pit_index] = 0
        
        ## Check for capturing condition
        #     if self.pits[player][pit_index] == 4:
        #         self.scores[player] += 4
        #         # self.scores[curr_player] += 4
        #         self.pits[player][pit_index] = 0
        
        ## record the final pit position
        final_player, final_pit_index = player, pit_index
        
        # ## keep moving until an unpopped pit is reached
        # while global_index + 1 < self.rows * self.columns:
        #     global_index += 1
        #     global_index = (global_index + 1)
        #     player, pit_index = self.gtop(global_index)
        #     if self.pits[player][pit_index] != 'X':
        #         break
        
        ## get the next pit, keep moving until an unpopped pit is reached
        while True:
            next_global_index += 1
            next_global_index %= self.rows * self.columns
            next_player, next_pit_index = self.gtop(next_global_index)
            if self.pits[next_player][next_pit_index] != 'X':
                break            
        
        ## if all the pits of one of the players have been popped
        if self.is_round_over():
            return

        ## figure out if the move is terminal

        ## non-terminal case
        if self.pits[next_player][next_pit_index] > 0:
            self.make_move(next_player, next_pit_index)
        # if self.pits[final_player][final_pit_index] > 0:
        #     self.make_move(final_player, final_pit_index)

        ## terminal case
        else:
            ## the player wins the seeds from the final pit
            # self.scores[player] += self.pits[final_player][final_pit_index]
            # self.pits[final_player][final_pit_index] = 0
            self.scores[player] += self.pits[player][pit_index]
            self.pits[player][pit_index] = 0            
            return

    def is_round_over(self):
        return all(pit == 0 or pit == 'X' for pit in self.pits[0]) or all(pit == 0 or pit == 'X' for pit in self.pits[1])
    
    def is_game_over(self):
        return all(pit == 'X' for pit in self.pits[0]) or all(pit == 'X' for pit in self.pits[1])

    def end_round(self):
        ## clear the seeds from the board
        for player in range(self.rows):
            for pit_index in range(self.columns):
                if self.pits[player][pit_index] != 'X' and self.pits[player][pit_index] > 0:
                    self.scores[player] += self.pits[player][pit_index]
                    self.pits[player][pit_index] = 0
        
        ## pop the player's pits that cannot be filled with 5 seeds from the player,
        ## then fill the rest with 5 seeds each from what the player accumulated
        for player in range(self.rows):
            n_fillable = min(self.columns, self.scores[player] // 5)
            n_popped = self.columns - n_fillable
            
            ## pop pits
            # for i in range(n_fillable, self.columns):
            for i in range(n_popped):
                self.pits[player][i] = 'X'
            
            ## fill the unpopped pits with the seeds each player currently has on their side
            for i in range(n_popped, self.columns):
                self.pits[player][i] = 5
                self.scores[player] -= 5

        # for player in range(self.rows):
        #     for pit_index in range(self.columns):
        #         if self.pits[player][pit_index] < 5:
        #             self.pits[player][pit_index] = 'X' # popper

        # # Refill pits for the next round
        # self.pits = [[5 for _ in range(self.columns)] for _ in range(self.rows)]

    def get_winner(self):
        return 0 if self.scores[0] > self.scores[1] else 1 if self.scores[1] > self.scores[0] else -1


def minimax(board, depth, maximizing_player):
    if depth == 0 or board.is_round_over():
        return board.scores[0] - board.scores[1], None

    if maximizing_player:
        max_eval = float('-inf')
        max_pit_index = None
        for pit_index in range(board.columns):
            if board.is_valid_move(0, pit_index):
                pits, scores = board.export_state()
                board.make_move(0, pit_index)
                eval, _ = minimax(board, depth - 1, False)

                # max_eval = max(max_eval, eval)
                if max_eval < eval:
                    max_eval = eval
                    max_pit_index = pit_index

                ## Undo the move
                # board.pits[0][pit_index] = 5
                board.import_state(pits, scores)
                
        return max_eval, max_pit_index
    else:
        min_eval = float('inf')
        for pit_index in range(board.columns):
            if board.is_valid_move(1, pit_index):
                pits, scores = board.export_state()
                board.make_move(1, pit_index)
                eval, _ = minimax(board, depth - 1, True)

                # min_eval = min(min_eval, eval)
                if min_eval > eval:
                    min_eval = eval
                    min_pit_index = pit_index

                ## Undo the move
                # board.pits[1][pit_index] = 5  
                board.import_state(pits, scores)

        return min_eval, min_pit_index


def get_best_move(board):
    # best_move = -1
    # max_eval = float('-inf')
    # for pit_index in range(board.columns):
    #     if board.is_valid_move(0, pit_index):
    #         board.make_move(0, pit_index)
    #         eval = minimax(board, 3, False)  # You can adjust the depth based on your preference
    #         board.pits[0][pit_index] = 5  # Undo the move

    #         if eval > max_eval:
    #             max_eval = eval
    #             best_move = pit_index

    # return best_move

    _, pit_index = minimax(board, 3, True)

    return pit_index


def main():
    board = PallanguzhiBoard()
    print("Initial state:")
    board.display_board()

    n_rounds = 1
    
    while not board.is_game_over():
        # print(f"Round {n_rounds}")

        ## for each round
        while not board.is_round_over():
            # board.display_board()

            # Player 1's move
            player1_move = get_best_move(board)
            print(f"Round {n_rounds}: Player 1 chose pit_index {player1_move}")
            board.make_move(0, player1_move)
            board.display_board()


            if board.is_round_over():
                break

            ## Player 2's move (You can implement your own logic for player 2)
            ## For simplicity, let's assume player 2 makes random moves
            # min_valid_index = -1
            # for possible_valid_index in range(board.columns):
            #     if board.pits[1][possible_valid_index] != 'X':
            #         min_valid_index = possible_valid_index
            #         break
            # player2_move = random.choice([i for i in range(min_valid_index, board.columns) if board.is_valid_move(1, i)])
            
            player2_move = random.choice([i for i in range(board.columns) if board.is_valid_move(1, i)])

            print(f"Round {n_rounds}: Player 2 chose pit_index {player2_move}")
            board.make_move(1, player2_move)
            board.display_board()
            

        n_rounds += 1

        board.end_round()
        print(f"State on cleaning up after round {n_rounds}:")
        board.display_board()

    winner = board.get_winner()
    if winner == -1:
        print("It's a tie!")
    else:
        print(f"Player {winner + 1} wins with a score of {board.scores[winner]} in addition to what's on the board!")
        



if __name__ == "__main__":
    main()
