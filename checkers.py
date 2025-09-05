import _json

class Bitboard:
    """A bitboard implementation for 8x8 board games like chess."""
    
    def __init__(self, value=0):
        """Initialize bitboard with a 64-bit integer."""
        self.board = value & 0xFFFFFFFFFFFFFFFF  # Ensure 64-bit
    
    def set_bit(self, square):
        """Set bit at given square (0-63)."""
        if 0 <= square <= 63:
            self.board |= (1 << square)
    
    def clear_bit(self, square):
        """Clear bit at given square (0-63)."""
        if 0 <= square <= 63:
            self.board &= ~(1 << square)
    
    def toggle_bit(self, square):
        """Toggle bit at given square (0-63)."""
        if 0 <= square <= 63:
            self.board ^= (1 << square)
    
    def is_set(self, square):
        """Check if bit is set at given square."""
        if 0 <= square <= 63:
            return bool(self.board & (1 << square))
        return False
    
    def pop_count(self):
        """Count number of set bits."""
        return bin(self.board).count('1')
    
    def find_first_set(self):
        """Find index of first set bit (least significant)."""
        if self.board == 0:
            return -1
        return (self.board & -self.board).bit_length() - 1
    
    def find_last_set(self):
        """Find index of last set bit (most significant)."""
        if self.board == 0:
            return -1
        return self.board.bit_length() - 1
    
    def get_set_bits(self):
        """Return list of all set bit positions."""
        positions = []
        temp = self.board
        while temp:
            pos = (temp & -temp).bit_length() - 1
            positions.append(pos)
            temp &= temp - 1  # Clear least significant bit
        return positions
    
    def __and__(self, other):
        """Bitwise AND operation."""
        return Bitboard(self.board & other.board)
    
    def __or__(self, other):
        """Bitwise OR operation."""
        return Bitboard(self.board | other.board)
    
    def __xor__(self, other):
        """Bitwise XOR operation."""
        return Bitboard(self.board ^ other.board)
    
    def __invert__(self):
        """Bitwise NOT operation."""
        return Bitboard(~self.board & 0xFFFFFFFFFFFFFFFF)
    
    def __lshift__(self, n):
        """Left shift operation."""
        return Bitboard((self.board << n) & 0xFFFFFFFFFFFFFFFF)
    
    def __rshift__(self, n):
        """Right shift operation."""
        return Bitboard(self.board >> n)
    
    def __str__(self):
        """String representation as 8x8 board."""
        result = []
        for rank in range(7, -1, -1):  # Start from rank 8 down to rank 1
            row_header = f" {rank * 8} |" if rank * 8 > 10 else f" 0{rank * 8} |"
            row = [row_header]
            for file in range(8):
                square = rank * 8 + file
                row.append('1' if self.is_set(square) else '0')
            result.append(" ".join(row))
        return '\n'.join(result)
    
    def __repr__(self):
        return f"Bitboard({self.board})"
    
    def to_hex(self):
        """Return hexadecimal representation."""
        return f"0x{self.board:016X}"
    
    def __print__(self):
        """Print the bitboard in a more readable format."""
        print(self.__str__(), "\n-------------------------\n")


class Move:
    def __init__(self, start, end, captured=[], is_promotion=False, is_jump=False):
        """
        Represents a checkers move.
        :param start: Starting square index (0-63)
        :param end: Ending square index (0-63)
        :param captured: List of captured square indices (for jumps)
        :param is_promotion: True if the move results in a king promotion
        """
        self.start = start       # original square
        self.end = end           # destination square
        self.captured = captured # list of captured squares (if any)
        self.is_promotion = is_promotion  # True if the move results in a king promotion
        self.deletion = False # Flag to mark if the move should be deleted
        self.is_jump = is_jump

    def __repr__(self):
        if self.captured:
            return f"-- Move({self.start} -> {self.end}, captures={self.captured}) "
        return f"-- Move({self.start} -> {self.end}{' (promote)' if self.is_promotion else ''}) "


class checkers:
    def __init__(self, turn=True, boards = {"NewBoard": True}):
        """Initialize the checkers game board."""
        # Set initial positions for checkers
        self.whitePieces = Bitboard()
        self.blackPieces = Bitboard()
        self.whiteKings = Bitboard()
        self.blackKings = Bitboard()

        if boards["NewBoard"]:
          n = 0 # Offset for checker pieces
          for i in range(0, 64, 2):
            if i > 0 and i % 8 == 0 :
              n = not n # Alternate rows for checker placement
            if i < 24:
                self.whitePieces.set_bit(i + n)  # Set bits for checkers on the board
            elif i >= 40:
                self.blackPieces.set_bit(i + n)
        else:
            correspondence = {
                "whitePieces": self.whitePieces,
                "blackPieces": self.blackPieces,
                "whiteKings": self.whiteKings,
                "blackKings": self.blackKings
            }
            # board ordered as (whitePieces, blackPieces, whiteKings, blackKings)
            for placements in boards:
                if placements in correspondence:
                    for square in boards[placements]:
                        correspondence[placements].set_bit(square)

        self.turn = turn # White's turn to move
    
    def forceMove(self, __from, __to, invalid = False): # an argument for when you wish to make impossible moves
      turn = self.whitePieces.__or__(self.whiteKings).is_set(__from)
      moves = self.computeMoves(__from, turn)
      print("Possible move ", moves)
      for move in moves:
        if move.end == __to:
            self.apply_move(move, turn)
            return move

    def printAllBoards(self):
      print("---------------------Debug Print---------------------")
      print("White Pieces:\n", self.whitePieces)
      print("Black Pieces:\n", self.blackPieces)
      print("White Kings:\n", self.whiteKings)
      print("Black Kings:\n", self.blackKings)
      print("Combined Board:\n", self.whitePieces.__or__(self.whiteKings).__or__(self.blackPieces).__or__(self.blackKings))
      print("---------------------Debug Print---------------------")

    def computeMoves(self, square, turn, move=None):
      try:
        moves = []
        attacker = self.whitePieces.__or__(self.whiteKings) if turn else self.blackPieces.__or__(self.blackKings)
        opponent = self.blackPieces.__or__(self.blackKings) if turn else self.whitePieces.__or__(self.whiteKings)

        directions = [9, 7] if turn else [-7, -9]
        
        # Adjust directions for edge cases
        if square % 8 == 0:
            directions.pop(1)
        if square % 8 == 7:
            directions.pop(0)

        if self.whiteKings.__or__(self.blackKings).is_set(square) or (move and move.is_promotion):
          directions += [-d for d in directions]
        
        for d in directions:
            target = square + d
            if move and target in move.captured:
                continue # skip already captured squares
            if not (0 <= target < 64):
                continue

            if not attacker.is_set(target) and not opponent.is_set(target):
                # quiet move only if no jump is in progress
                if move is None:
                    moves.append( Move(square, target, is_promotion = target >= 56 if turn else target <= 7 ))

            elif opponent.is_set(target):
                jump_square = target + d
                edge_case = target % 8 == 0 or target % 8 == 7 # Prevent warping from side to side when capturing
                if not edge_case and 0 <= jump_square < 64 and not attacker.is_set(jump_square) and not opponent.is_set(jump_square):
                    if move is None:
                        new_move = Move(square, jump_square,
                                        is_jump=True,
                                        captured=[target],
                                        is_promotion=jump_square >= 56 if turn else jump_square <= 7)
                    else:
                        # clone existing chain and extend it
                        new_move = Move(move.start, jump_square,
                                        captured=move.captured + [target],
                                        is_jump=True,
                                        is_promotion=move.is_promotion or (jump_square >= 56 if turn else jump_square <= 7))
                    # recurse to extend jump chains
                    extended = self.computeMoves(jump_square, turn, new_move)
                    if extended:
                        moves.extend(extended)
                    else:
                        moves.append(new_move)

        # if any jumps exist, remove quiet moves
        if any(m.is_jump for m in moves):
          moves = [m for m in moves if m.is_jump]

        # Deduplicate exact duplicates
        seen = set()
        unique = []
        for m in moves:
            key = (m.start, m.end, tuple(m.captured))
            if key not in seen:
                seen.add(key)
                unique.append(m)
        return unique
      
      except:
        print(f"Error in computeMoves for... square: {square}, \nturn: {turn}, \nprevious_move_computed: {move}")
        self.printAllBoards()

    def apply_move(self, move, maximizing_player):
      """Apply a move to the board."""
      if maximizing_player and not move.is_promotion:  # White
        if self.whitePieces.is_set(move.start):
          self.whitePieces.clear_bit(move.start)
          self.whitePieces.set_bit(move.end)
        elif self.whiteKings.is_set(move.start):
          self.whiteKings.clear_bit(move.start)
          self.whiteKings.set_bit(move.end)
      elif not maximizing_player and not move.is_promotion:  # Black
        # Applying a move for black
        if self.blackPieces.is_set(move.start):
          self.blackPieces.clear_bit(move.start)
          self.blackPieces.set_bit(move.end)
        elif self.blackKings.is_set(move.start) or move.is_promotion:
          self.blackKings.clear_bit(move.start)
          self.blackKings.set_bit(move.end)

      # Remove captured pieces
      if move.captured:
        for cap in move.captured:
          self.whitePieces.clear_bit(cap)
          self.whiteKings.clear_bit(cap)
          self.blackPieces.clear_bit(cap)
          self.blackKings.clear_bit(cap)
      
      if move.is_promotion:
        self.whitePieces.clear_bit(move.start) if maximizing_player else self.blackPieces.clear_bit(move.start)
        self.whiteKings.set_bit(move.end) if maximizing_player else self.blackKings.set_bit(move.end)
      
      # print(f"Applied move: {move} by {'white' if maximizing_player else 'black'}")
      # self.whitePieces.__or__(self.whiteKings).__or__(self.blackPieces).__or__(self.blackKings).__print__()

    def undo_move(self, move, prev_state, maximizing_player):
      """Restore board to prev_state (tuples of bitboards)."""
      (self.whitePieces.board,
      self.blackPieces.board,
      self.whiteKings.board,
      self.blackKings.board) = prev_state
  
    def evaluate(self, kingValue=3):
      white_mob = sum(len(self.computeMoves(sq, True)) for sq in range(64) if self.whitePieces.__or__(self.whiteKings).is_set(sq))
      black_mob = sum(len(self.computeMoves(sq, False)) for sq in range(64) if self.blackPieces.__or__(self.blackKings).is_set(sq))
      
      white_score = (self.whitePieces.pop_count() +
                    self.whiteKings.pop_count() * kingValue +
                    0.1 * white_mob)
      black_score = (self.blackPieces.pop_count() +
                    self.blackKings.pop_count() * kingValue +
                    0.1 * black_mob)
      return white_score - black_score

    
    def minimax(self, depth, alpha, beta, maximizing_player):
      """Minimax with alpha-beta pruning."""
      if depth == 0:
          return self.evaluate()

      # Generate moves for this side
      moves = []
      for square in range(64):
          if maximizing_player: # Maxing for white
              if self.whitePieces.__or__(self.whiteKings).is_set(square):
                  moves.extend(self.computeMoves(square, maximizing_player))
          else:
              if self.blackPieces.__or__(self.blackKings).is_set(square):
                  moves.extend(self.computeMoves(square, maximizing_player))

      if not moves: # We don't have any moves left
        return self.evaluate()

      if maximizing_player:
          max_eval = float('-inf')
          for move in moves:
              prev_state = (self.whitePieces.board,
                            self.blackPieces.board,
                            self.whiteKings.board,
                            self.blackKings.board)

              self.apply_move(move, maximizing_player)
              eval = self.minimax(depth - 1, alpha, beta, False)
              self.undo_move(move, prev_state, maximizing_player)

              max_eval = max(max_eval, eval)
              alpha = max(alpha, eval)
              if beta <= alpha:
                  break
          return max_eval
      else:
          min_eval = float('inf')
          for move in moves:
              prev_state = (self.whitePieces.board,
                            self.blackPieces.board,
                            self.whiteKings.board,
                            self.blackKings.board)

              self.apply_move(move, maximizing_player)
              eval = self.minimax(depth - 1, alpha, beta, True)
              self.undo_move(move, prev_state, maximizing_player)

              min_eval = min(min_eval, eval)
              beta = min(beta, eval)
              if beta <= alpha:
                  break
          return min_eval

    def get_best_move(self, depth, maximizing_player):
        """Return the best move using minimax search."""
        best_move = None
        best_eval = float('-inf') if maximizing_player else float('inf')

        moves = []
        for square in range(64):
          if maximizing_player:
            if self.whitePieces.__or__(self.whiteKings).is_set(square):
              moves.extend(self.computeMoves(square, maximizing_player))
          else:
            if self.blackPieces.__or__(self.blackKings).is_set(square):
              moves.extend(self.computeMoves(square, maximizing_player))
        
        # if any jumps exist, remove quiet moves
        if any(m.is_jump for m in moves):
          moves = [m for m in moves if m.is_jump]

        for move in moves:
            prev_state = (self.whitePieces.board,
                        self.blackPieces.board,
                        self.whiteKings.board,
                        self.blackKings.board)

            self.apply_move(move, maximizing_player)
            eval = self.minimax(depth - 1, float('-inf'), float('inf'), not maximizing_player)
            self.undo_move(move, prev_state, maximizing_player)

            if maximizing_player and eval > best_eval:
                best_eval = eval
                best_move = move
            elif not maximizing_player and eval < best_eval:
                best_eval = eval
                best_move = move

        return best_move, best_eval

def intToCoordinates(integer):
  return [integer % 8, integer // 8]

def recordCurrentBoard(game):
  # whitePieces: [0, 2, 4, 6, 9, 11, 13, 15, 16, 18, 20, 22, 25, 0] | blackPieces: [0, 32, 36, 38, 41, 47, 48, 52, 54, 57, 59, 61, 63, 0] | whiteKings : [0, 0] | blackKings: [0, 0]
  output_board = f"whitePieces: {[0] + game.whitePieces.get_set_bits() + [0]} | blackPieces: {[0] + game.blackPieces.get_set_bits() + [0]} | whiteKings : {[0] + game.whiteKings.get_set_bits() + [0]} | blackKings: {[0] + game.blackKings.get_set_bits() + [0]}"
  with open("output_board.txt", "w") as f:
      f.write(output_board)
      f.close()
  print(output_board)

def returnIntList(input_str):
    try:
      return [int(x) for x in input_str.split(",") if x.strip().isdigit()]
    except ValueError:
      return False
    
def returnIntPosition(input_str):
  try:
    result = int()
    if input_str[0].strip().lower().isdigit():
      result = int(input_str)
    else:
      col = "abcdefgh".index(input_str[0].lower())
      result = (int(input_str[1]) - 1) * 8 + col
    
    if result < 0 or result > 63:
      raise ValueError
    
    return result
  except ValueError:
    print("invalid board position, please input again or type exit to quit")
    return False

def intToPosition(integer):
  return f"{'abcdefgh'[integer%8]}{integer//8 + 1}"
 
if __name__ == "__main__":
    move = 0
    output = ""
    try:
      print("Welcome to Checkers AI!")
      print("Type 'exit' or 'quit' at any prompt to quit the game.")
      new_board = input("Input 'custom' for custom setup in output_board.txt\nUse new board config? (y/n): ").strip().lower()
      
      if new_board == 'y':
        start_board = {"NewBoard": True}
    
      elif new_board == 'custom':
        start_board = {"NewBoard": False,}
        with open("output_board.txt", "r") as f:
            line = f.read()
            for l in line.split("|"):
              parameters = l.split(":")
              values = []
              for element in parameters[1].split(","):
                try:
                  values.append(int(element))
                except:
                  pass
              start_board[parameters[0].strip()] = values
    
      else:
        start_board = {"NewBoard": False}
        print("Here input will be processed after completion of all 4 categories. If you wish to quit, type 'exit' or 'quit' at any prompt and press enter for the rest of the inputs.")
        white_pieces = input("Enter white pieces positions (comma-separated, e.g 2,4,6): ")
        black_pieces = input("Enter black pieces positions (comma-separated, e.g 32,36,38): ")
        white_kings = input("Enter white kings positions (comma-separated, e.g): ")
        black_kings = input("Enter black kings positions (comma-separated, e.g): ")
    
        category_pieces = ("whitePieces", "blackPieces", "whiteKings", "blackKings")
        pieces = (white_pieces, black_pieces, white_kings, black_kings)
        piece_index = 0
        
        # Parse and give the list of integers for each piece category
        while True:
          try:
            if returnIntList(pieces[piece_index]):
              start_board[category_pieces[piece_index]] = returnIntList(pieces[piece_index])
              piece_index += 1
    
            if piece_index >= 4:
              for i in range(4):
                start_board[category_pieces[i]] = pieces[i] 
            break
          
          except ValueError:
            print(f"Invalid input. Please enter comma-separated integers for {category_pieces[piece_index]}.")
            pieces[piece_index] = input()
            if pieces[piece_index].strip().lower() in ('exit', 'quit'):
              break
            continue    
    
      game = checkers(turn=True, boards=start_board)
    
      # Game loop
      while True:
        move += 1
        best_move, score = game.get_best_move(depth=5, maximizing_player=1)
        
        current_state = (game.whitePieces, game.blackPieces, game.whiteKings, game.blackKings)
        
        game_board = game.whitePieces.__or__(game.whiteKings).__or__(game.blackPieces).__or__(game.blackKings)
        game_board.__print__()
        if move == 1:
          output += "{\n"
        output += f" move: {best_move},\n evaluation: {score},\n moveNumber : {move},\n"
        output += f" final_answer :[{intToPosition(best_move.start)}, {intToPosition(best_move.end)}],\n"
        output += f" pieceStart: {intToCoordinates(best_move.start)},\n pieceEnd: {intToCoordinates(best_move.end)},\n"
        output +=  " status: OK,\n statusMessage: Move applied successfully, waiting for next move\n"
        game.apply_move(best_move, maximizing_player=1)
        print(output + "}")
        print(game.computeMoves(59, 1))
        next_moves = game.computeMoves(50, 1)
        print(next_moves)
        print([__m.is_promotion for __m in next_moves])
        print(game.whiteKings.is_set(59))
        print(game.whitePieces.is_set(59))
        user_move = input().split(" ") # Stops here to wait for user input

        
        for i in range(len(user_move)):
          user_move[i] = user_move[i].strip()
          
          
        if game.forceMove(returnIntPosition(user_move[0]), returnIntPosition(user_move[1])):
          output = "{\n moveAccepted: True\n"
        
        else:
          move -= 1
          game.undo_move(move, current_state, 1)
          output = "{\n moveAccepted: False,\n status: INVALID INPUT" + "}"
          continue
        
        if user_move in ('exit', 'quit'):
          break
    
    
    except:
        
      print("Some error occured")