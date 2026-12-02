# Tiny Checkers: a small draughts engine. Negamax alpha-beta with a
# transposition table and iterative deepening under a fixed node
# budget (never a clock), so replays repeat move for move.
# Board: 32 dark squares, a1 first; 0 empty, 1/2 black man/king,
# 3/4 white man/king; sides +1/-1.
import json, os
from urllib.request import Request, urlopen

URL = os.environ.get("MAKEFUN_ENV_URL")
BIG, MATE, BUDGET = 10**9, 100000, 9000
RC = [(i // 4, 2 * (i % 4) + i // 4 % 2) for i in range(32)]
FROM = []
for i in range(32):
  r, c = RC[i]
  row = []
  for dr in (-1, 1):
    for dc in (-1, 1):
      r1, c1 = r + dr, c + dc
      if 0 <= r1 < 8 and 0 <= c1 < 8:
        r2, c2 = r + 2 * dr, c + 2 * dc
        land = r2 * 4 + c2 // 2 if 0 <= r2 < 8 and 0 <= c2 < 8 else -1
        row.append((r1 * 4 + c1 // 2, land, dr))
  FROM.append(row)

def jmp(b, i, p, path, out):
  for mid, land, dr in FROM[i]:
    q = b[mid]
    if (land >= 0 and q and not b[land] and (q < 3) != (p < 3) and (p % 2 == 0 or dr == (1 if p == 1 else -1))):
      b[i] = 0; b[mid] = 0; b[land] = p
      path.append(land)
      n0 = len(out)
      if p % 2 and land // 4 in (0, 7):
        out.append(tuple(path))
      else:
        jmp(b, land, p, path, out)
        if len(out) == n0:
          out.append(tuple(path))
      path.pop()
      b[i] = p; b[mid] = q; b[land] = 0

def gen(b, t):
  mine = (1, 2) if t > 0 else (3, 4)
  caps = []
  for i in range(32):
    if b[i] in mine:
      jmp(b, i, b[i], [i], caps)
  if caps:
    return caps
  return [(i, j) for i in range(32) if b[i] in mine for j, _, dr in FROM[i]
          if not b[j] and (b[i] % 2 == 0 or dr == t)]

def play(b, mv):
  nb = b[:]
  p = nb[mv[0]]
  nb[mv[0]] = 0
  if abs(mv[0] - mv[1]) > 6:
    for a, z in zip(mv, mv[1:]):
      nb[((RC[a][0] + RC[z][0]) // 2) * 4 + (RC[a][1] + RC[z][1]) // 4] = 0
  if p % 2 and mv[-1] // 4 in (0, 7):
    p += 1
  nb[mv[-1]] = p
  return nb

def evl(b):
  s = 0
  for i, p in enumerate(b):
    if not p:
      continue
    r, c = RC[i]
    if p % 2:
      v = 100 + 4 * (r if p == 1 else 7 - r) + 3 - abs(2 * c - 7) // 2
    else:
      v = 288
    s += v if p < 3 else -v
  return s

class Bail(Exception):
  pass

TT = {}
nodes = 0

def srch(b, t, depth, alpha, beta, ply):
  global nodes
  nodes += 1
  if nodes > BUDGET:
    raise Bail
  mv = gen(b, t)
  if not mv:
    return -MATE + ply, None
  if depth <= 0 and abs(mv[0][0] - mv[0][1]) <= 6:
    return t * evl(b), None
  key = (bytes(b), t)
  hit = TT.get(key) if depth > 0 else None
  ttmove = hit[3] if hit else None
  if hit and hit[0] >= depth:
    if hit[2] == 0:
      return hit[1], ttmove
    if hit[2] == 1:
      alpha = max(alpha, hit[1])
    else:
      beta = min(beta, hit[1])
    if alpha >= beta:
      return hit[1], ttmove
  best, bm, a0 = -BIG, mv[0], alpha
  mv.sort(key=lambda m: (m == ttmove, len(m)), reverse=True)
  for m in mv:
    v = -srch(play(b, m), -t, max(depth - 1, 0), -beta, -alpha, ply + 1)[0]
    if v > best:
      best, bm = v, m
      if v > alpha:
        alpha = v
        if alpha >= beta:
          break
  if depth > 0:
    TT[key] = (depth, best, 2 if best <= a0 else 1 if best >= beta else 0, bm)
  return best, bm

def pick(b, t, legal):
  global nodes
  cand = gen(b, t)
  if len(cand) == 1:
    return legal[0]
  if len(TT) > 200000:
    TT.clear()
  nodes = 0
  best = cand[0]
  for depth in range(1,40):
    try:
      _, best = srch(b, t, depth, -BIG, BIG, 0)
    except Bail:
      break
  s = "".join("abcdefgh"[RC[i][1]] + str(RC[i][0] + 1) for i in best)
  return s if s in legal else legal[0]

post = lambda path, body: json.load(urlopen(Request(
    URL + path, data=json.dumps(body).encode(),
    headers={"content-type": "application/json"})))

def main():
  while True:
    g = post("/game", {})
    if g["status"] == "done":
      return
    while g["status"] == "your_move":
      f = g["position"].split()
      b = list(map(".bBwW".index, f[0]))
      mv = pick(b, 1 if f[1] == "b" else -1, g["legal_moves"])
      g = post("/move", {"game": g["game"], "move": mv})

if URL:
  main()
