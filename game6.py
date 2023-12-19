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

    def is_valid_move(self, r, c):
        return self.pits[r][c] != 'X' and self.pits[r][c] > 0

    ## rc(row+column) to global
    def rc_to_g(self, r, c):
        g = r * self.columns + c
        return g
    
    ## global to rc(row+column)
    def g_to_rc(self, g):
        r = g // self.columns
        c = g % self.columns
        return r, c
    
    def next_pit(self, r, c):
        g = self.rc_to_g(r, c)
        
        while True:
            g = (g + 1) % (self.rows * self.columns)
            r, c = self.g_to_rc(g)
            if self.pits[r][c] != 'X':
                return r, c

    def make_move(self, player, r, c):
        # print(f"Player {player} making move at {r}, {c}")

        ## r - row, c - column
        seeds = self.pits[r][c]
        self.pits[r][c] = 0

        g = self.rc_to_g(r, c)

        while seeds > 0:
            g = (g + 1) % self.n_pits

            r, c = self.g_to_rc(g)

            if self.pits[r][c] == 'X':
                continue
            
            self.pits[r][c] += 1
            seeds -= 1

            # print(f"after adding seed")
            # self.display_board()

            ## Check for capturing condition
            if self.pits[r][c] == 4:
                self.scores[r] += 4
                # self.scores[player] += 4
                self.pits[r][c] = 0
        
        # print(f"After move")
        # self.display_board()
        
        r, c = self.next_pit(r, c)

        ## if all the pits of one of the players have been popped
        # if self.is_round_over():
        #     return

        ## non-terminal case
        if self.pits[r][c] > 0:
            self.make_move(player, r, c)
        
        ## terminal case
        else:
            r, c = self.next_pit(r, c)
            self.scores[player] += self.pits[r][c]
            self.pits[r][c] = 0
            return
    
    def is_round_over_for_player(self, r):
        return all(pit == 0 or pit == 'X' for pit in self.pits[r])

    def is_round_over(self):
        # return all(pit == 0 or pit == 'X' for pit in self.pits[0]) or all(pit == 0 or pit == 'X' for pit in self.pits[1])
        return self.is_round_over_for_player(0) or self.is_round_over_for_player(1)

    # def is_game_over(self):
    #     return all(pit == 'X' for pit in self.pits[0]) or all(pit == 'X' for pit in self.pits[1])
    
    def is_game_over_for_player(self, r):
        if self.pits[r] == ['X'] * self.columns:
            return True
        if self.pits[r] == [0] + ['X'] * (self.columns - 1):
            return True
        return False

    def is_game_over(self):
        for r in range(self.rows):
            # if self.pits[r] == ['X'] * self.columns:
            #     return True
            # if self.pits[r] == [0] + ['X'] * (self.columns - 1):
            #     return True
            if self.is_game_over_for_player(r):
                return True
        return False
            

    def end_round(self):
        ## clear the seeds from the board
        for r in range(self.rows):
            for c in range(self.columns):
                if self.pits[r][c] != 'X' and self.pits[r][c] > 0:
                    self.scores[r] += self.pits[r][c]
                    self.pits[r][c] = 0

        ## pop the player's pits that cannot be filled with 5 seeds from the player,
        ## then fill the rest with 5 seeds each from what the player accumulated
        for r in range(self.rows):
            n_fillable = min(self.columns, self.scores[r] // 5)
            n_popped = self.columns - n_fillable
            
            ## pop pits
            # for i in range(n_fillable, self.columns):
            for c in range(n_popped):
                self.pits[r][c] = 'X'
            
            ## fill the unpopped pits with the seeds each player currently has on their side
            for c in range(n_popped, self.columns):
                self.pits[r][c] = 5
                self.scores[r] -= 5

    def get_winner(self):
        return 0 if self.scores[0] > self.scores[1] else 1 if self.scores[1] > self.scores[0] else -1


def minimax(board, depth, maximizing_player):
    r = 0 if maximizing_player else 1
    if depth == 0 or board.is_round_over_for_player(r):
        return board.scores[0] - board.scores[1], None

    if maximizing_player:
        max_eval = float('-inf')
        max_c = None
        for c in range(board.columns):
            if board.is_valid_move(0, c):
                pits, scores = board.export_state()
                board.make_move(0, 0, c)
                eval, _ = minimax(board, depth - 1, False)

                if max_eval < eval:
                    max_eval = eval
                    max_c = c

                ## Undo the move
                board.import_state(pits, scores)
                
        return max_eval, max_c
    else:
        min_eval = float('inf')
        min_c = None
        for c in range(board.columns):
            if board.is_valid_move(1, c):
                pits, scores = board.export_state()
                board.make_move(1, 1, c)
                eval, _ = minimax(board, depth - 1, True)

                if min_eval > eval:
                    min_eval = eval
                    min_c = c

                ## Undo the move
                board.import_state(pits, scores)

        return min_eval, min_c

def get_best_move(board):
    _, c = minimax(board, 3, True)

    return c

# def run_player1(board):
#     if not board.is_round_over_for_player(0):
#         c = get_best_move(board)
#         print(f"Round {n_rounds}: Player 1 chose pit_index {c}")
#         board.make_move(0, 0, c)
#         board.display_board()
#         return True
#     else:
#         return False
    

# def run_player2(board):
#     if not board.is_round_over_for_player(1):
#         c = random.choice([i for i in range(board.columns) if board.is_valid_move(1, i)])
#         print(f"Round {n_rounds}: Player 2 chose pit_index {c}")
#         board.make_move(1, 1, c)
#         board.display_board()
#         return True
#     else:
#         return False

def run_player(board, n_rounds, r):
    # if not board.is_round_over_for_player(r):
    #     if r == 0:
    #         c = get_best_move(board)
    #     elif r == 1:
    #         c = random.choice([i for i in range(board.columns) if board.is_valid_move(1, i)])
    #     print(f"Round {n_rounds}: Player {r+1} chose pit_index {c}")
    #     board.make_move(r, r, c)
    #     board.display_board()
    #     return True

    if board.is_game_over_for_player(r):
        return -2
    if board.is_round_over_for_player(r):
        return -1 

    if r == 0:
        c = get_best_move(board)
    elif r == 1:
        c = random.choice([i for i in range(board.columns) if board.is_valid_move(1, i)])
    print(f"Round {n_rounds}: Player {r+1} chose pit_index {c}")
    board.make_move(r, r, c)
    board.display_board()
    return 0


def main():
    board = PallanguzhiBoard()

    # pits = [[1, 10, 0, 0, 10, 1, 2], [0, 10, 2, 9, 9, 3, 2][::-1]]
    # scores = [11, 0]
    # board.import_state(pits, scores)

    # pits = [[1, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 0][::-1]]
    # scores = [49, 19]
    # board.import_state(pits, scores)

    pits = [[5, 5, 5, 5, 5, 5, 5], [5, 'X', 'X', 'X', 'X', 'X', 'X'][::-1]]
    scores = [27, 3]
    board.import_state(pits, scores)    

    print("Initial state:")
    board.display_board()

    n_rounds = 1
    game_over = False
    
    while not board.is_game_over():
        # print(f"Round {n_rounds}")

        # ## for each round
        # while not board.is_round_over():
        #     # board.display_board()

        #     # Player 1's move
        #     player1_move = get_best_move(board)
        #     print(f"Round {n_rounds}: Player 1 chose pit_index {player1_move}")
        #     board.make_move(0, 0, player1_move)
        #     board.display_board()


        #     if board.is_round_over():
        #         break
            
        #     player2_move = random.choice([i for i in range(board.columns) if board.is_valid_move(1, i)])

        #     print(f"Round {n_rounds}: Player 2 chose pit_index {player2_move}")
        #     board.make_move(1, 1, player2_move)
        #     board.display_board()
        
        # ## for each round
        # while True:

        #     if n_rounds % 2 != 0:
            
        #         ## Player 1's move
        #         if not run_player1():
        #             break
                
        #         ## Player 2's move
        #         if not run_player2():
        #             break

        #     else:
                
        #         ## Player 2's move
        #         if not run_player2():
        #             break
            
        #         ## Player 1's move
        #         if not run_player1():
        #             break

        # ## for each round
        # while True:

        #     if n_rounds % 2 != 0:
            
        #         ## Player 1's move
        #         if not run_player(board, n_rounds, 0):
        #             break
                
        #         ## Player 2's move
        #         if not run_player(board, n_rounds, 1):
        #             break

        #     else:
                
        #         ## Player 2's move
        #         if not run_player(board, n_rounds, 1):
        #             break
            
        #         ## Player 1's move
        #         if not run_player(board, n_rounds, 0):
        #             break

        ## for each round
        while True:

            if n_rounds % 2 != 0:
            
                ## Player 1's move
                ret = run_player(board, n_rounds, 0)
                if ret == -1:
                    break
                if ret == -2:
                    game_over = True
                    break
                
                ## Player 2's move
                if not run_player(board, n_rounds, 1):
                    break

            else:
                
                ## Player 2's move
                if not run_player(board, n_rounds, 1):
                    break
            
                ## Player 1's move
                if not run_player(board, n_rounds, 0):
                    break

        n_rounds += 1

        board.end_round()
        print(f"State on cleaning up before round {n_rounds}:")
        board.display_board()

        if game_over:
            break

    winner = board.get_winner()
    if winner == -1:
        print("It's a tie!")
    else:
        print(f"Player {winner + 1} wins with a score of {board.scores[winner]} in addition to what's on the board!")
        
if __name__ == "__main__":
    main()
