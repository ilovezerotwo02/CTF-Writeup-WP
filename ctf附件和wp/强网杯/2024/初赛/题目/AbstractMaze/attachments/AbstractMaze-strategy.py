from abc import ABC, abstractmethod
from queue import Queue
import random

class DFS:
    def __init__(self, mapp):
        self.m = mapp
        self.path = []
        self.visited = set()
        self.h = len(self.m)
        self.w = len(self.m[0])

    def walkable(self, x, y):
        if (not 0 <= x < self.h) or (not 0 <= y < self.w):
            return False
        if (x, y) in self.visited:
            return False
        return self.m[x][y] == 0

    def neighbours(self, x, y):
        nei = []
        # down, right, up, left
        directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if self.walkable(nx, ny):
                nei.append((nx, ny))
        return nei

    def getPath(self, x=1, y=1):
        if self.m[x][y] == 1:
            return [], [(x, y)]

        self.visited.add((x, y))
        self.path.append((x, y))

        while self.path:
            pos = self.path[-1]
            if pos == (self.h-2, self.w-2):
                return self.path, self.visited

            nei = self.neighbours(*pos)
            if nei:
                self.path.append(nei[0])
                self.visited.add(nei[0])
                continue
            else:
                bt = self.path.pop()
                continue
        return [], []


class BFS:
    def __init__(self, mapp):
        self.m = mapp
        self.route = {}
        self.visited = set()
        self.h = len(self.m)
        self.w = len(self.m[0])

    def walkable(self, x, y):
        if (not 0 <= x < self.h) or (not 0 <= y < self.w):
            return False
        if (x, y) in self.visited:
            return False
        return self.m[x][y] == 0

    def neighbours(self, x, y):
        nei = []
        # up, down, left, right
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if self.walkable(nx, ny):
                nei.append((nx, ny))
        return nei

    def run(self, x=1, y=1):
        q = Queue()
        q.put((x, y))
        while not q.empty():
            pos = q.get()
            # print(pos)
            if pos == (self.h-2, self.w-2):
                return
            self.visited.add(pos)
            nei = self.neighbours(*pos)
            for n in nei:
                q.put(n)
                self.visited.add(n)
                if n not in self.route:
                    self.route[n] = pos

    def getPath(self, x=1, y=1):
        if self.m[x][y] == 1:
            return [], [(x, y)]
        
        self.run(x, y)
        path = [(self.h-2, self.w-2)]
        while 1:
            if path[-1] not in self.route:
                return [], []

            lastpos = self.route[path[-1]]
            path.append(lastpos)
            if lastpos == (x, y):
                break
        return path[::-1], []


class Turn(ABC):
    def __init__(self, mapp):
        self.m = mapp
        self.visited = set()
        self.path = []
        self.h = len(self.m)
        self.w = len(self.m[0])
        self.direct = 0
        self.move = (1, 0)

    @abstractmethod
    def _turn(self):
        pass

    def valid(self, x, y):
        return self.m[x][y] == 0

    def getPath(self, x=1, y=1):
        if self.m[x][y] == 1:
            return [], [(x, y)]
        
        self.path.append((x, y))
        turn = False
        while 1:
            # print((x, y), self.direct)
            if (x, y, self.direct) not in self.visited:
                self.visited.add((x, y, self.direct))
            else:
                return [], self.path
            
            if x == self.h-2 and y == self.w-2:
                return self.path, []

            nxt = (x + self.move[0], y + self.move[1])
            if not self.valid(*nxt):
                if turn:
                    break
                turn = True
                self._turn()
                continue

            turn = False
            self.path.append(nxt)
            x, y = nxt
        return [], self.path


class LeftOnly(Turn):
    def __init__(self, mapp):
        super().__init__(mapp)

    def _turn(self):
        # down, right, up, left
        dd = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        self.direct = (self.direct + 1) % 4
        self.move = dd[self.direct]


class RightOnly(Turn):
    def __init__(self, mapp):
        super().__init__(mapp)

    def _turn(self):
        # down, left, up, right
        dd = [(1, 0), (0, -1), (-1, 0), (0, 1)]
        self.direct = (self.direct + 1) % 4
        self.move = dd[self.direct]


class RandomTurn(Turn):
    def __init__(self, mapp):
        super().__init__(mapp)

    def _turn(self):
        # down, left, up, right
        dd = [(1, 0), (0, -1), (-1, 0), (0, 1)]
        self.move = random.choice(dd)


class stick2LeftWall:

    def __init__(self, mapp):
        self.m = mapp
        self.path = []
        self.visited = set()
        self.h = len(self.m)
        self.w = len(self.m[0])
        self.direct = 0
        self.stickto = 0
        self.move = (1, 0)
        self.cor = (0, 0)

    def stickToWall(self, x, y):
        if self.m[x-1][y] == 1:
            s = 0 # up
        elif self.m[x][y+1] == 1:
            s = 1 # right
        elif self.m[x+1][y] == 1:
            s = 2 # down
        elif self.m[x][y-1] == 1:
            s = 3 # left
        else:
            return False
        self.stickto = s
        self.direct = (s + 1) % 4
        dd = [(-1, 0), (0, 1), (1, 0), (0, -1)]
        self.move = dd[self.direct]
        self.cor = (self.move[0] + dd[self.direct-1][0], self.move[1] + dd[self.direct-1][1])
        # breakpoint()
        
        return True
    
    def findWall(self, x, y):
        if self.m[x-1][y] or self.m[x+1][y] or self.m[x][y+1] or self.m[x][y-1]:
            return x, y
        self.path.append((x, y))
        return self.findWall(x-1, y)

    def getPath(self, x=1, y=1):
        if self.m[x][y] == 1:
            return [], [(x, y)]
        
        x, y = self.findWall(x, y)
        self.stickToWall(x, y)
        self.path.append((x, y))
        
        while 1:
            self.path.append((x, y))
            if (x, y, self.direct, self.stickto) not in self.visited:
                self.visited.add((x, y, self.direct, self.stickto))
            else:
                return [], self.path
            
            if x == self.h-2 and y == self.w-2:
                return self.path, []
            
            dd = [(-1, 0), (0, 1), (1, 0), (0, -1)]
            self.move = dd[self.direct]
            self.cor = (self.move[0] + dd[self.direct-1][0], self.move[1] + dd[self.direct-1][1])
        
            
            nxt = (x + self.move[0], y+ self.move[1])            
            nxt_cor = (x + self.cor[0], y + self.cor[1])

            if self.m[nxt[0]][nxt[1]] == 1:
                self.direct = (self.direct + 1) % 4
                self.stickto = (self.stickto + 1) % 4
                self.path.pop()
                continue
            
            if self.m[nxt_cor[0]][nxt_cor[1]] == 0:
                self.path.append(nxt)
                self.direct = (self.direct - 1) % 4
                self.stickto = (self.stickto - 1) % 4
                x, y = nxt_cor
                continue

            x, y = nxt

        return 