from minimax_ai import (
    evaluate_board,
    get_successors,
    get_best_successor_minimax
)

class AlphaBetaAI:

    WIN_SCORE = 100000


    def __init__(self, ai_color, depth=4):

        self.ai_color = ai_color
        self.depth = depth

        self.nodes_evaluated = 0
        self.pruned_branches = 0

        self.best_board = None


    def get_opponent(self, color):

        if color == "brown":
            return "beige"

        return "brown"

    def order_moves(self, successors, maximizing):

        ordered = []

        for move, new_board in successors:

            score = evaluate_board(
                new_board,
                self.ai_color
            )

            ordered.append(
                (move, new_board, score)
            )

        ordered.sort(
            key=lambda item: item[2],
            reverse=maximizing
        )

        result = []

        for move, new_board, score in ordered:
            result.append((move, new_board))

        return result


    def alpha_beta(
        self,
        board,
        depth,
        alpha,
        beta,
        maximizing,
        current_player
    ):


        self.nodes_evaluated += 1

        if depth == 0:

            return evaluate_board(
                board,
                self.ai_color
            ), None

        successors = get_successors(
            board,
            current_player
        )

        if not successors:

            if maximizing:
                return -self.WIN_SCORE - depth, None

            return self.WIN_SCORE + depth, None

        if depth > 1:
            successors = self.order_moves(
                successors,
                maximizing
            )

        best_move = None


        if maximizing:

            max_eval = float("-inf")

            for move, new_board in successors:

                evaluation, _ = self.alpha_beta(
                    new_board,
                    depth - 1,
                    alpha,
                    beta,
                    False,
                    self.get_opponent(current_player)
                )

                if evaluation > max_eval:

                    max_eval = evaluation
                    best_move = move

                alpha = max(alpha, max_eval)


                if beta <= alpha:

                    self.pruned_branches += 1
                    break

            return max_eval, best_move



        else:

            min_eval = float("inf")

            for move, new_board in successors:

                evaluation, _ = self.alpha_beta(new_board,depth - 1,alpha,beta,True,self.get_opponent(current_player))

                if evaluation < min_eval:

                    min_eval = evaluation
                    best_move = move

                beta = min(beta, min_eval)

                if beta <= alpha:

                    self.pruned_branches += 1
                    break

            return min_eval, best_move


    def get_best_move_alpha_beta(self, board):

        self.nodes_evaluated = 0
        self.pruned_branches = 0
        self.best_board = None

        successors = get_successors(
            board,
            self.ai_color
        )

        if not successors:
            return None

        successors = self.order_moves(
            successors,
            True
        )

        alpha = float("-inf")
        beta = float("inf")

        best_move = None
        best_value = float("-inf")

        for move, new_board in successors:

            evaluation, _ = self.alpha_beta(new_board,self.depth - 1,alpha,beta,False,self.get_opponent(self.ai_color))

            if evaluation > best_value:

                best_value = evaluation
                best_move = move
                self.best_board = new_board

            alpha = max(alpha, best_value)

        return best_move


    def get_best_move(self, board, algorithm):

        if algorithm == "alpha_beta":

            return self.get_best_move_alpha_beta(board)

        elif algorithm == "minimax":

            self.nodes_evaluated = 0
            self.pruned_branches = 0

            move, self.best_board = get_best_successor_minimax(
                board,
                self.depth,
                self.ai_color
            )

            return move

        else:

            raise ValueError("Unknown search algorithm")


    def set_difficulty(self, level):

        if level == "easy":

            self.depth = 2

        elif level == "medium":

            self.depth = 4

        elif level == "hard":

            self.depth = 6

        else:

            raise ValueError("Invalid difficulty level")



    def choose_move(self,board,algorithm="alpha_beta",difficulty="medium"):

        self.set_difficulty(difficulty)

        best_move = self.get_best_move(board,algorithm)

        return best_move