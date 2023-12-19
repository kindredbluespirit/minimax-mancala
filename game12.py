from copy import deepcopy
import random
# import numpy as np
import time

# import sys
# sys.setrecursionlimit(3000)

## config #################################################

## global or local
is_global = True

## scores or fours
is_scores = True

## minimax depth
depth1 = 4
depth2 = 4

## player1 func
player1func = "minimax_move(board, depth1, True)"
# player1func = "random_move(board, r)"
# player1func = "greedy_move(board, r)"
# player1func = "manual_move(board, r)"

## player2 func
player2func = "minimax_move(board, depth2, False)"
# player2func = "random_move(board, r)"
# player2func = "greedy_move(board, r)"
# player2func = "manual_move(board, r)"

##########################################################

class PallanguzhiBoard:
    def __init__(self):
        self.rows = 2
        self.columns = 7
        self.n_pits = self.rows * self.columns
        self.pits = [[5 for _ in range(self.columns)] for _ in range(self.rows)]  
        self.scores = [0, 0]
        self.fours = [0, 0]
    
    def export_state(self):
        pits_copy = deepcopy(self.pits)
        scores_copy = deepcopy(self.scores)
        fours_copy = deepcopy(self.fours)
        return pits_copy, scores_copy, fours_copy
    
    def import_state(self, pits, scores, fours=None):
        self.pits = deepcopy(pits)
        self.scores = deepcopy(scores)
        if fours == None:
            self.fours = [0] * self.rows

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

    def make_move(self, player, r, c, fuzzyrun=False):

        ## fuzzy decision
        if fuzzyrun:
            random_c = random_move(self, r)
            prob = 0.8
            rnjesus = random.random()
            if rnjesus > prob:
                c = random_c
            print(f"pit_index after fuzzy logic: {c}")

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

            ## Check for capturing condition
            if self.pits[r][c] == 4:
                self.scores[r] += 4
                # self.scores[player] += 4
                self.pits[r][c] = 0

                self.fours[r] += 1
        
        r, c = self.next_pit(r, c)

        ## if all the pits of one of the players have been popped
        # if self.is_round_over():
        #     return

        ## non-terminal case
        if self.pits[r][c] > 0:
            self.make_move(player, r, c, fuzzyrun=False)
        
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
    
    def is_game_over_for_player(self, r):
        if self.pits[r] == ['X'] * self.columns:
            return True
        if self.pits[r] == ['X'] * (self.columns - 1) + [0]:
            return True
        
        # ## after clearing the board
        # if self.pits[r] == [0] * self.columns and self.scores[r] < 2 * 5:
        #     return True
        
        return False

    def is_game_over(self):
        for r in range(self.rows):
            if self.is_game_over_for_player(r):
                return True
        return False
            
    def clear_board(self):
        ## clear the seeds from the board
        for r in range(self.rows):
            for c in range(self.columns):
                if self.pits[r][c] != 'X' and self.pits[r][c] > 0:
                    self.scores[r] += self.pits[r][c]

                    ## don't clear the X pits
                    # self.pits[r][c] = 0
                
                ## clear the X pits
                self.pits[r][c] = 0
            
            self.fours[r] = 0

    def start_new_round(self):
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

        ## global scores
        if is_global and is_scores:
            return board.scores[0] - board.scores[1], None

        ## global fours
        if is_global and not is_scores:
            return board.fours[0] - board.fours[1], None

        ## local scores/fours
        return 0, None

    if maximizing_player:
        max_eval = float('-inf')
        max_c = None
        for c in range(board.columns):
            if board.is_valid_move(0, c):
                pits, scores, fours = board.export_state()
                
                board.make_move(0, 0, c)
                eval, _ = minimax(board, depth - 1, False)

                ## local scores(captures), fours
                if not is_global:
                    _, new_scores, new_fours = board.export_state()
                    if is_scores:
                        diff = [i-j for i,j in zip(new_scores, scores)]
                    else:
                        ## fours
                        diff = [i-j for i,j in zip(new_fours, fours)]
                    diff = diff[0] - diff[1]
                    eval += diff

                if max_eval < eval:
                    max_eval = eval
                    max_c = c

                ## Undo the move
                board.import_state(pits, scores, fours)
                
        return max_eval, max_c
    else:
        min_eval = float('inf')
        min_c = None
        for c in range(board.columns):
            if board.is_valid_move(1, c):
                pits, scores, fours = board.export_state()

                board.make_move(1, 1, c)
                eval, _ = minimax(board, depth - 1, True)

                ## local scores(captures), fours
                if not is_global:
                    _, new_scores, new_fours = board.export_state()
                    if is_scores:
                        diff = [i-j for i,j in zip(new_scores, scores)]
                    else:
                        ## fours
                        diff = [i-j for i,j in zip(new_fours, fours)]
                    diff = diff[0] - diff[1]
                    eval += diff

                if min_eval > eval:
                    min_eval = eval
                    min_c = c

                ## Undo the move
                board.import_state(pits, scores, fours)

        return min_eval, min_c

def get_best_move(board, depth=3):
    _, c = minimax(board, depth, True)
    return c

def minimax_move(board, depth=3, maximizing_player=True):
    _, c = minimax(board, depth, maximizing_player)
    return c

def random_move(board, r):
    return random.choice([i for i in range(board.columns) if board.is_valid_move(r, i)])

def greedy_move(board, r):
    max_c, max_n = -1, -1
    for c, n in enumerate(board.pits[r]):
        if n == 'X':
            continue
        if max_n < n:
            max_c, max_n = c, n
    # return np.argmax(board.pits[r])
    return c

def manual_move(board, r):
    c = input(f"Your (player {r+1}'s) move: ")
    # c = board.columns - 1 - int(c) if r == 1 else int(c)
    c = int(c)
    assert 0 <= c and c < board.columns
    assert board.is_valid_move(r, c)
    return c

def run_player(board, n_rounds, r):
    if not board.is_round_over_for_player(r):
        if r == 0:
            c = eval(player1func)
        elif r == 1:
            c = eval(player2func)
        print(f"Round {n_rounds}: Player {r+1} chose pit_index {c}")
        board.make_move(r, r, c, True)
        board.display_board()
        return True
    else:
        return False

def main():
    board = PallanguzhiBoard()

    # pits = [[1, 10, 0, 0, 10, 1, 2], [0, 10, 2, 9, 9, 3, 2][::-1]]
    # scores = [11, 0]
    # board.import_state(pits, scores)

    # pits = [[1, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 0][::-1]]
    # scores = [49, 19]
    # board.import_state(pits, scores)

    # pits = [[5, 5, 5, 5, 5, 5, 5], [5, 'X', 'X', 'X', 'X', 'X', 'X'][::-1]]
    # scores = [27, 3]
    # board.import_state(pits, scores)

    # pits = [[2, 0, 1, 15, 3, 2, 0], [2, 3, 2, 1, 2, 1, 2]]
    # scores = [23, 11]
    # fours = [19, 21]
    # ## player = 1
    # ## c = 3
    # board.import_state(pits, scores, fours)

    start_time = time.time()

    print("Initial state:")
    board.display_board()

    ## player 1 begins
    # n_rounds = 1

    ## player 2 begins
    n_rounds = 2
    
    while not board.is_game_over():

        ## for each round
        while True:

            if n_rounds % 2 != 0:
            
                ## Player 1's move
                if not run_player(board, n_rounds, 0):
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
        
        game_over = False
        if board.is_game_over():
            game_over = True

        board.clear_board()
        print(f"State on clearing board after {n_rounds}:")
        board.display_board()

        # if board.is_game_over():
        if game_over:
            break
        
        n_rounds += 1
        board.start_new_round()
        print(f"State on initializing the board before round {n_rounds}:")
        board.display_board()

    winner = board.get_winner()
    if winner == -1:
        print("It's a tie!")
    else:
        board.clear_board()
        print(f"State on clearing the board after the game has ended:")
        board.display_board()
        print(f"Player {winner + 1} wins with a score of {board.scores[winner]}!")
    
    end_time = time.time()

    elapsed_time = end_time - start_time
        
if __name__ == "__main__":
    main()
