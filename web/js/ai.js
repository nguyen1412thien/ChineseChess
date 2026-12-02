// AI Cờ Tướng nâng cấp: Opening Book + MVV-LVA + Alpha-Beta + Quiescence Search + Iterative Deepening
(function (global) {
  const { getLegalMoves, applyMove, isInCheck, toNotation } = global.Xiangqi;

  const PIECE_VALUES = {
    K: 10000,
    R: 900,
    C: 450,
    H: 400,
    E: 200,
    A: 200,
    P: 100,
  };

  // Bảng thưởng vị trí cho quân Đỏ (Đen lật ngược hàng)
  const PAWN_PST = [
    [9,  9,  9, 11, 13, 11,  9,  9,  9],
    [19, 24, 34, 42, 44, 42, 34, 24, 19],
    [19, 24, 32, 37, 37, 37, 32, 24, 19],
    [19, 23, 27, 29, 30, 29, 27, 23, 19],
    [14, 18, 20, 27, 29, 27, 20, 18, 14],
    [7,   0, 13,  0, 16,  0, 13,  0,  7],
    [7,   0,  7,  0, 15,  0,  7,  0,  7],
    [0,   0,  0,  0,  0,  0,  0,  0,  0],
    [0,   0,  0,  0,  0,  0,  0,  0,  0],
    [0,   0,  0,  0,  0,  0,  0,  0,  0],
  ];

  const HORSE_PST = [
    [4,  8, 16, 12,  4, 12, 16,  8,  4],
    [4, 10, 28, 16,  8, 16, 28, 10,  4],
    [12, 14, 16, 20, 18, 20, 16, 14, 12],
    [8, 24, 18, 24, 20, 24, 18, 24,  8],
    [6, 16, 14, 18, 16, 18, 14, 16,  6],
    [4, 12, 16, 14, 12, 14, 16, 12,  4],
    [2,  6,  8,  6, 10,  6,  8,  6,  2],
    [4,  2,  8,  8,  4,  8,  8,  2,  4],
    [0,  2,  4,  4, -2,  4,  4,  2,  0],
    [0, -4,  0,  0,  0,  0,  0, -4,  0],
  ];

  const ROOK_PST = [
    [14, 14, 12, 18, 16, 18, 12, 14, 14],
    [16, 20, 18, 24, 26, 24, 18, 20, 16],
    [12, 12, 12, 18, 18, 18, 12, 12, 12],
    [12, 18, 16, 22, 22, 22, 16, 18, 12],
    [12, 14, 12, 18, 18, 18, 12, 14, 12],
    [12, 16, 14, 20, 20, 20, 14, 16, 12],
    [6,  10,  8, 14, 14, 14,  8, 10,  6],
    [4,   8,  6, 14, 12, 14,  6,  8,  4],
    [8,   4,  8, 16,  8, 16,  8,  4,  8],
    [-2, 10,  6, 14, 12, 14,  6, 10, -2],
  ];

  const CANNON_PST = [
    [6,  4,  0, -10, -12, -10,  0,  4,  6],
    [2,  2,  0,  -4, -14,  -4,  0,  2,  2],
    [2,  2,  0, -10,  -8, -10,  0,  2,  2],
    [0,  0, -2,   4,  10,   4, -2,  0,  0],
    [0,  0,  0,   2,   8,   2,  0,  0,  0],
    [-2, 0,  4,   2,   6,   2,  4,  0, -2],
    [0,  0,  0,   2,   4,   2,  0,  0,  0],
    [4,  0,  8,   6,  10,   6,  8,  0,  4],
    [0,  2,  4,   6,   6,   6,  4,  2,  0],
    [0,  0,  2,   6,   6,   6,  2,  0,  0],
  ];

  // Sách khai cuộc chuẩn cho 4 nước đầu (theo ký hiệu Việt Nam)
  const OPENING_BOOK = {
    // Nước 1 Đỏ
    '': ['P2-5', 'P8-5', 'B3.1', 'B7.1', 'T3.5', 'M2.3'],
    // Đáp trả Pháo đầu
    'P2-5': ['M8.7', 'M2.3', 'P8-5', 'P2-5'],
    'P8-5': ['M2.3', 'M8.7', 'P2-5', 'P8-5'],
    // Đáp trả Tiên nhân chỉ lộ
    'B3.1': ['P8-5', 'B7.1', 'T3.5', 'M8.7'],
    'B7.1': ['P2-5', 'B3.1', 'T7.5', 'M2.3'],
    // Đáp trả Phi tượng / Khởi mã
    'T3.5': ['P8-5', 'M8.7', 'B7.1'],
    'T7.5': ['P2-5', 'M2.3', 'B3.1'],
    'M2.3': ['B7.1', 'P8-5', 'M8.7'],
    'M8.7': ['B3.1', 'P2-5', 'M2.3'],
    // Nước 2 Đỏ sau Pháo đầu - Bình phong mã
    'P2-5 M8.7': ['M2.3', 'X1-2', 'B3.1'],
    'P8-5 M2.3': ['M8.7', 'X9-8', 'B7.1'],
    // Nước 2 Đen sau Bình phong mã
    'P2-5 M8.7 M2.3': ['X9-8', 'B7.1', 'M2.3'],
    'P8-5 M2.3 M8.7': ['X1-2', 'B3.1', 'M8.7'],
  };

  function pstBonus(type, r, c, side) {
    const row = side === 'r' ? r : 9 - r;
    if (type === 'P') return PAWN_PST[row][c];
    if (type === 'H') return HORSE_PST[row][c];
    if (type === 'R') return ROOK_PST[row][c];
    if (type === 'C') return CANNON_PST[row][c];
    return 0;
  }

  function boardKey(board, side) {
    let s = side + '|';
    for (let r = 0; r < 10; r++) {
      for (let c = 0; c < 9; c++) {
        s += board[r][c] || '.';
      }
      s += '/';
    }
    return s;
  }

  function evaluateBoard(board, aiSide) {
    let score = 0;
    let redAdvisors = 0;
    let blackAdvisors = 0;
    let redElephants = 0;
    let blackElephants = 0;

    for (let r = 0; r < 10; r++) {
      for (let c = 0; c < 9; c++) {
        const p = board[r][c];
        if (!p) continue;
        const side = p[0];
        const type = p[1];
        let val = PIECE_VALUES[type] + pstBonus(type, r, c, side);

        // Tốt qua sông giá trị hơn rõ rệt
        if (type === 'P') {
          const crossed = side === 'r' ? r <= 4 : r >= 5;
          if (crossed) val += 75;
        }
        // Xe kiểm soát cột thoáng (không bị Tốt mình cản)
        if (type === 'R') {
          let ownPawnOnCol = false;
          for (let rr = 0; rr < 10; rr++) {
            if (board[rr][c] === side + 'P') {
              ownPawnOnCol = true;
              break;
            }
          }
          if (!ownPawnOnCol) val += 16;
        }
        // Pháo đầu ở trục giữa gây áp lực mạnh
        if (type === 'C' && c === 4) {
          val += 18;
        }
        if (type === 'A') {
          if (side === 'r') redAdvisors++;
          else blackAdvisors++;
        }
        if (type === 'E') {
          if (side === 'r') redElephants++;
          else blackElephants++;
        }

        score += side === aiSide ? val : -val;
      }
    }

    // Thưởng cặp Sĩ + Tượng liên kết bảo vệ Tướng, phạt nhẹ nếu mất hết Sĩ
    const redShield = (redAdvisors === 2 ? 25 : redAdvisors === 0 ? -30 : 0) + (redElephants === 2 ? 20 : 0);
    const blackShield = (blackAdvisors === 2 ? 25 : blackAdvisors === 0 ? -30 : 0) + (blackElephants === 2 ? 20 : 0);
    score += aiSide === 'r' ? redShield - blackShield : blackShield - redShield;

    return score;
  }

  function moveScoreHint(board, m) {
    const victim = board[m.toR][m.toC];
    if (victim) {
      const attacker = board[m.fromR][m.fromC];
      // MVV-LVA: ưu tiên ăn quân to bằng quân nhỏ
      return 10000 + PIECE_VALUES[victim[1]] * 10 - PIECE_VALUES[attacker[1]];
    }
    return 0;
  }

  function orderMoves(board, moves) {
    return moves.sort((a, b) => moveScoreHint(board, b) - moveScoreHint(board, a));
  }

  // Quiescence Search: giải quyết dứt điểm các chuỗi ăn quân ở nút lá (tránh hiệu ứng chân trời)
  function quiescence(board, alpha, beta, maximizing, turnSide, aiSide, qDepth) {
    const standPat = evaluateBoard(board, aiSide);
    if (qDepth <= 0) return standPat;

    if (maximizing) {
      if (standPat >= beta) return beta;
      if (standPat > alpha) alpha = standPat;

      const captures = getLegalMoves(board, turnSide).filter((m) => Boolean(board[m.toR][m.toC]));
      orderMoves(board, captures);
      const opp = turnSide === 'r' ? 'b' : 'r';

      for (const m of captures) {
        const next = applyMove(board, m);
        const val = quiescence(next, alpha, beta, false, opp, aiSide, qDepth - 1);
        if (val > alpha) alpha = val;
        if (alpha >= beta) return beta;
      }
      return alpha;
    } else {
      if (standPat <= alpha) return alpha;
      if (standPat < beta) beta = standPat;

      const captures = getLegalMoves(board, turnSide).filter((m) => Boolean(board[m.toR][m.toC]));
      orderMoves(board, captures);
      const opp = turnSide === 'r' ? 'b' : 'r';

      for (const m of captures) {
        const next = applyMove(board, m);
        const val = quiescence(next, alpha, beta, true, opp, aiSide, qDepth - 1);
        if (val < beta) beta = val;
        if (alpha >= beta) return alpha;
      }
      return beta;
    }
  }

  function alphabeta(board, depth, alpha, beta, maximizing, turnSide, aiSide, deadline) {
    if (deadline && Date.now() > deadline) {
      return evaluateBoard(board, aiSide);
    }

    const moves = getLegalMoves(board, turnSide);
    if (moves.length === 0) {
      return maximizing ? -99999 - depth : 99999 + depth;
    }
    if (depth === 0) {
      return quiescence(board, alpha, beta, maximizing, turnSide, aiSide, 4);
    }

    const opp = turnSide === 'r' ? 'b' : 'r';
    orderMoves(board, moves);

    if (maximizing) {
      let best = -Infinity;
      for (const m of moves) {
        const next = applyMove(board, m);
        const val = alphabeta(next, depth - 1, alpha, beta, false, opp, aiSide, deadline);
        if (val > best) best = val;
        if (best > alpha) alpha = best;
        if (alpha >= beta) break;
      }
      return best;
    } else {
      let best = Infinity;
      for (const m of moves) {
        const next = applyMove(board, m);
        const val = alphabeta(next, depth - 1, alpha, beta, true, opp, aiSide, deadline);
        if (val < best) best = val;
        if (best < beta) beta = best;
        if (alpha >= beta) break;
      }
      return best;
    }
  }

  function pickOpeningBookMove(board, aiSide, historyNotations) {
    if (!Array.isArray(historyNotations) || historyNotations.length > 3) return null;
    const key = historyNotations.join(' ');
    const candidates = OPENING_BOOK[key];
    if (!candidates || candidates.length === 0) return null;

    const legal = getLegalMoves(board, aiSide);
    const matching = [];
    for (const m of legal) {
      const note = toNotation(board, m);
      if (candidates.includes(note)) matching.push(m);
    }
    if (matching.length === 0) return null;
    return matching[Math.floor(Math.random() * matching.length)];
  }

  // 9 mốc độ khó thuật toán (1 = dễ nhất .. 9 = mạnh nhất; mốc 10 dùng Gemini LLM)
  const AI_TIERS = {
    1: { depth: 1, timeMs: 80, noise: 120, useBook: false },
    2: { depth: 2, timeMs: 110, noise: 65, useBook: false },
    3: { depth: 2, timeMs: 150, noise: 30, useBook: false },
    4: { depth: 3, timeMs: 180, noise: 18, useBook: true },
    5: { depth: 3, timeMs: 220, noise: 8, useBook: true },
    6: { depth: 4, timeMs: 260, noise: 3, useBook: true },
    7: { depth: 4, timeMs: 360, noise: 0, useBook: true },
    8: { depth: 5, timeMs: 520, noise: 0, useBook: true },
    9: { depth: 6, timeMs: 850, noise: 0, useBook: true },
  };

  function chooseBestMove(board, aiSide, level, historyNotations = [], recentPositions = []) {
    const moves = getLegalMoves(board, aiSide);
    if (moves.length === 0) return null;

    const tierNum = Math.max(1, Math.min(9, Number(level) || 5));
    const tier = AI_TIERS[tierNum];

    if (tier.useBook) {
      const bookMove = pickOpeningBookMove(board, aiSide, historyNotations);
      if (bookMove) return bookMove;
    }

    // Đếm số lần lặp lại thế cờ để tránh AI đi lặp vô tận
    const posCounts = Object.create(null);
    for (const k of recentPositions) {
      posCounts[k] = (posCounts[k] || 0) + 1;
    }

    const maxDepth = tier.depth;
    const timeLimitMs = tier.timeMs;
    const deadline = Date.now() + timeLimitMs;
    const opp = aiSide === 'r' ? 'b' : 'r';

    orderMoves(board, moves);
    let globalBestMove = moves[0];

    for (let depth = 1; depth <= maxDepth; depth++) {
      if (depth > 2 && Date.now() > deadline) break;

      let bestScore = -Infinity;
      let bestMoves = [];
      let aborted = false;

      for (const m of moves) {
        if (depth > 2 && Date.now() > deadline) {
          aborted = true;
          break;
        }
        const next = applyMove(board, m);
        let score = alphabeta(next, depth - 1, -Infinity, Infinity, false, opp, aiSide, deadline);
        if (isInCheck(next, opp)) score += 20;

        // Phạt nặng nước đi lặp thế cờ đã xuất hiện gần đây
        const nextKey = boardKey(next, opp);
        const seen = posCounts[nextKey] || 0;
        if (seen >= 2) score -= 900;
        else if (seen === 1) score -= 280;

        if (tier.noise > 0) {
          score += (Math.random() - 0.5) * tier.noise;
        }

        if (score > bestScore) {
          bestScore = score;
          bestMoves = [m];
        } else if (score === bestScore) {
          bestMoves.push(m);
        }
      }

      if (!aborted && bestMoves.length > 0) {
        globalBestMove = bestMoves[Math.floor(Math.random() * bestMoves.length)];
        // Đưa nước tốt nhất lên đầu cho vòng Iterative Deepening tiếp theo
        const idx = moves.indexOf(globalBestMove);
        if (idx > 0) {
          moves.splice(idx, 1);
          moves.unshift(globalBestMove);
        }
      }
    }

    return globalBestMove;
  }

  // Đánh giá độ tụt điểm của nước người chơi vừa đi (depth 2 + Quiescence + Opening Book)
  function evaluateMoveQuality(boardBefore, actualMove, playerSide, historyNotations = []) {
    const moves = getLegalMoves(boardBefore, playerSide);
    if (moves.length === 0) return { drop: 0, bestMove: null };

    // Không bao giờ chấm sai lầm nếu người chơi đi nước chuẩn trong sách khai cuộc
    if (Array.isArray(historyNotations) && historyNotations.length <= 3) {
      const key = historyNotations.join(' ');
      const book = OPENING_BOOK[key];
      const actualNote = toNotation(boardBefore, actualMove);
      if (book && book.includes(actualNote)) {
        return { drop: 0, bestMove: actualMove };
      }
    }

    const opp = playerSide === 'r' ? 'b' : 'r';
    orderMoves(boardBefore, moves);
    const evalDeadline = Date.now() + 90;

    let bestScore = -Infinity;
    let bestMove = moves[0];
    for (const m of moves) {
      const next = applyMove(boardBefore, m);
      const score = alphabeta(next, 2, -Infinity, Infinity, false, opp, playerSide, evalDeadline);
      if (score > bestScore) {
        bestScore = score;
        bestMove = m;
      }
    }

    const actualNext = applyMove(boardBefore, actualMove);
    const actualScore = alphabeta(actualNext, 2, -Infinity, Infinity, false, opp, playerSide, 0);
    return {
      drop: Math.max(0, bestScore - actualScore),
      bestMove,
    };
  }

  global.XiangqiAI = { chooseBestMove, evaluateMoveQuality, boardKey };
})(window);
