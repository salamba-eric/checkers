#include <cstdint>
#include <iostream>
#include <vector>
#include <stdexcept>

struct Move {
  public:
    int start;
    int end;
    std::vector <int> captures;
    bool is_promotion;
    bool is_jump;
    bool is_none = true; // Should remain true for uninstantiated moves

  void reassignEnd(const int endSquare) {
    this->end = endSquare;
  }
};

struct checkers_engine {
  /*
   * Rules :
   *  8 x 8 board.
   *  12 pieces (men) per side.
   *  Kings move backwards and forward one square (English variant).
   *  Multiple captures * have * to be made if available.
   *  Only kings can capture backwards.
   *  Promotion upon reaching the last row.
   *  Promotion is not counted as a move and captures can be made after promotion in a single move.
   *  Captures have to be made.
   *  Failure to capture when required will result in the forfeiture of that piece.
   */

  // Defining the tables
  int max_player = 1; // Maxing for white
  uint64_t whitePieces = 0ULL;
  uint64_t blackPieces = 0ULL;
  uint64_t whiteKings = 0ULL;
  uint64_t blackKings = 0ULL;

  // sets a given bitboard with the digit at the given square set to one
  static void setBit(uint64_t &bitBoard, const int square) {
    std::cout << "Highlight square - " << square << std::endl;
    bitBoard |= (1ULL << square);
  }

  // sets a given bitboard with the digit at the given square set to zero
  static void clearBit(uint64_t bitBoard, const int square) {
    bitBoard &= ~(1ULL << square);
  }

  // Returns true if the bit from a square of a digit board is one and false otherwise
  static bool getBit(const uint64_t bitBoard, const int square) {
    return (bitBoard & (1ULL << square)) == 1ULL << square;
  }

  // Prints the board
  static void printBitBoard(const uint64_t bitBoard) {
    for (int rank = 7; rank >= 0; rank--) {
      for (int file = 0; file < 8; file++) {
        const int sq = rank * 8 + file;
        std::cout << ((bitBoard >> sq) & 1ULL) << " ";
      }
      std::cout << "\n";
    }
    std::cout << "\n" << "-------------------------------" << std::endl;
  }

  // Figure out if the current player is moving forward or back
  std::vector<int> getDirection(const int square) const {
    if (getBit(this->whiteKings | this->whitePieces, square)) {
      return std::vector<int>{9, 7};
    } else if (getBit(this->blackKings | this->blackPieces, square)) {
      return std::vector<int>{-9, -7};
    } else {std::cout << "The square is not occupied"; throw std::runtime_error("The square is not occupied"); return {};}
  }

  // Updates direction and promotion status for a piece
  static std::vector<int> checkPromotion(const int square, Move& move, std::vector<int> direction) {
    bool promotion = false;
    bool is_white = false;

    if (direction[0] > 0){is_white = true;}

    // Fix a move from an edge case
    if ((square % 8 != 0 || square % 8 != 7) && direction.size() == 1) {
      if (direction[0] < 0) direction = {-9, -7};
      else {direction = {9, 7};}
    }

    // Fix moving to an edge
    if (square % 8 == 0){direction = {direction[0]};}
    if (square % 8 == 7){direction = {direction[1]};}

    if (~ is_white && square < 8) { promotion = true;}
    else if (is_white && square > 56){  promotion = true;}

    if (promotion) {
      move.is_promotion = true;
      direction.insert(direction.end(), direction.begin(), direction.end());
    }
    return direction;
  }

  // Loops recursively to get a piece's moves
  std::vector<Move> get_moves(const uint64_t attacker, const uint64_t defender, std::vector<int> direction, const int square, Move previous_move) {
    std::vector<Move> moves;
    direction = checkPromotion(square, previous_move, direction);

    for (const int d : direction) {
      const int target = square + d;
      if (0 > target || target > 63) continue;
      // Jumping to an empty square
      if (~getBit(attacker | defender, target)) {

        if (previous_move.is_jump) {

        } else {
            const Move new_move {square, target, {}, false, false, false};
            moves.push_back(new_move);
        }
      }

      // Capturing a piece
      if (getBit(defender, target)) {
        const int jump_to = target + d;
        if (0 > jump_to || jump_to > 63 || getBit(attacker | defender, jump_to)) continue;

        if (previous_move.is_none) { // Normal capture
          const Move new_move {square, jump_to, {target}, false, true, false};
          get_moves(attacker, defender, direction, jump_to, new_move);
        } else { // Extended capture
          previous_move.reassignEnd(jump_to);
          previous_move.captures.push_back(target);
          get_moves(attacker, defender, direction, jump_to, previous_move);
        }


      }
    }
  }

  // gathers all the constant values then calls the function to return all moves for a piece
  std::vector<Move> getMoves(const int square) {
    std::vector<int> direction = getDirection(square);

    // Throw skip if the square is unoccupied
    if (direction.empty()){ throw std::runtime_error("The square is not occupied"); return std::vector <Move>{}; }

    // Get the two classes
    uint64_t attacker; uint64_t defender;
    if (direction[0] < 0) {
      attacker = this-> blackPieces | this-> blackKings;
      defender = this-> whitePieces | this-> whiteKings;
    }
    else {
      attacker = this-> whitePieces | this-> whiteKings;
      defender = this-> blackPieces | this-> blackKings;
    }

    // Remove invalid jump cases
    if (square % 8 == 0) { direction = {direction[0]};}
    if (square % 8 == 7) { direction = {direction[1]};}

    // Add the king's moves
    if (getBit(this-> whiteKings | this->blackKings, square)) {
      direction.insert(direction.end(), direction.begin(), direction.end());
    }


    return get_moves(attacker, defender, direction, square,
      Move {0, 0, {}, false, false, true});

  }

  //Return the integer evealuation of the board state
  int evaluate(const uint64_t maxPlayer, const uint64_t minPlayer, const uint64_t maxPlayerKings, const uint64_t minPlayerKings) {
    int score = 0;
    int kingMult = 5;

    score += __builtin_popcount(maxPlayer) + __builtin_popcount(maxPlayerKings) * kingMult;
    score -= __builtin_popcount(minPlayer) - __builtin_popcount(minPlayerKings) * kingMult;
    return score;
  };


};


int main() {
  checkers_engine checkers;
  constexpr uint64_t blackPieces = 0xAA55AA0000000000ULL;
  constexpr uint64_t whitePieces = 0x0000000000AA55AAULL ;
  constexpr uint64_t allPieces = blackPieces | whitePieces;
  checkers_engine::printBitBoard(allPieces);
  const Move none_move {0, 0, {0}, false, false  };

  checkers.whitePieces = whitePieces;
  checkers.blackPieces = blackPieces;
  checkers.getMoves(0);

  return 0;
};