import math
import random
from time import sleep

class State:
    def __init__(self, currentPos, mask):
        self.currentPos = currentPos # a bit string, has a 1 in the position of current player's pieces
        self.mask = mask # a bit string, has a 1 in the position of any player's pieces

class Node:
    def __init__(self, state, parent=None):
        self.state = state
        
        self.parent = parent
        self.children = []

        self.visits = 0
        self.totalScore = 0      # score from the perspective of the player picking to go to this node

        self.columnsToExpand = []
        for c in range(WIDTH):
            if CanPlay(self.state, c):
                self.columnsToExpand.append(c)

        self.isGameOverNode =(len(self.columnsToExpand) == 0) or (WinningBoard(self.state))

    def AllChildrenExpanded(self):
        return len(self.columnsToExpand) == 0

    def Expand(self):
        if self.AllChildrenExpanded():
            return None
        move = random.choice(self.columnsToExpand)
        new_node = Node(Play(self.state, move), self)

        self.children.append(new_node)
        self.columnsToExpand.remove(move)
        return new_node


def CanPlay(state, column):
    return (state.mask & TOP_MASKS[column]) == 0 # checks if there's a piece in the top row of the column

def Play(state, column):
    new_currentPos = state.currentPos ^ state.mask             # bitwise xor the two variables. This will switch the current_pos to have ones represent the other player.
    new_mask = state.mask | (state.mask + BOTTOM_MASKS[column])   # add a one to the column we're adding a piece to, by adding 1 at the bottom of the column (causing overflow), then bitwise or to get the previous 1s back.
    return State(new_currentPos, new_mask)

    
def WinningBoard(state):
    pos = state.currentPos ^ state.mask  # need to look at the board from the perspective of the player who made the last move.
    
    # horizontal
    m = pos & (pos >> (HEIGHT+1))    # leaves a 1 only in places with a 1 and a 1 to their right
    win = m & (m >> (2*(HEIGHT+1)))    # leaves a 1 only in places with a 1 and 1 two places to their right. (so overall, this guarantees a horizontal 4)
    if win != 0:
        return True

    # vertical
    m = pos & (pos >> 1)             # leaves ones with a 1 above
    win = m & (m >> 2)               # leaves ones with 1 two places above (guarantees a vertical 4)
    if win != 0:
        return True

    # diagonal down
    m = pos & (pos >> HEIGHT)        # checks down and right
    win = m & (m >> (2*HEIGHT))      # checks down 2 and right 2
    if win != 0:
        return True

    # diagonal up
    m = pos & (pos >> (HEIGHT+2))        # checks up and right
    win = m & (m >> (2*(HEIGHT + 2)))      # checks up 2 and right 2
    if win != 0:
        return True

    return False
                

C = math.sqrt(2)

def UCB1(node):
    if node.visits == 0:
        return None
    exploitation = node.totalScore / node.visits

    parentV = node.parent.visits
    v = node.visits
    exploration = C * math.sqrt( math.log(parentV) / v )

    return exploitation + exploration
    

def SelectionPolicy(node):
    unvisited = []
    for n in node.children:
        if n.visits == 0: # any node with 0 visits will have an infinitely high exploration term
            unvisited.append(n)
    if len(unvisited) > 0:
        return random.choice(unvisited)
        
    maxUCB1 = UCB1(node.children[0])   # find child with highest UCB1 value
    selectedNode = node.children[0]
    for i in range(len(node.children)-1):
        n = node.children[i+1]
        val = UCB1(n)
        if val > maxUCB1:
            maxUCB1 = val
            selectedNode = n
    return selectedNode
    

def Rollout(node):
    state = node.state
    count = 0
    while not WinningBoard(state):
        
        availableColumns = []
        for c in range(WIDTH):
            if CanPlay(state, c):
                availableColumns.append(c)
        if len(availableColumns) == 0:
            return 0       # no available move and wasn't a winning board state, so its a tie
        
        move = random.choice(availableColumns)
        state = Play(state, move)
        count += 1

    if count % 2 == 0:
        return 1      # its the original player's turn to make a move, but the game has been won already, so the other player won. (score is from the perspective of the player picing the node)
    else:
        return -1     # its the other player's turn to make a move, but the game has been won already, so the other player lost. (score is from the perspective of the player picing the node)
    

def Backtrack(node, result):
    while node != None:
        node.visits += 1
        node.totalScore += result
        
        node = node.parent
        result = -result       # from the perspective of the opposite player now

def MCTS(startNode):
    if startNode.isGameOverNode:
        return
    
    for i in range(10000):
        node = startNode
        while (node.AllChildrenExpanded() and (not node.isGameOverNode)): # use selection policy until a node with unexpanded children is found (or an end game node)
            node = SelectionPolicy(node)

        if (not node.isGameOverNode):
            node = node.Expand()

        result = Rollout(node)
        Backtrack(node, result)


def MakeAMove(node):
    selectedNode = None         # pick child with the most visits (most reliable statistic - and also, nodes picked more will have been picked cause they were exploited)
    maxVisits = -1
    for n in node.children:
        if n.visits > maxVisits:
            maxVisits = n.visits
            selectedNode = n

    return selectedNode

def NonMCTS_Move(currentNode):
    found = False
    for n in currentNode.children:
        if (n.state.currentPos == targetState.currentPos) and (n.state.mask == targetState.mask):
            currentNode = n
            found = True
            break
    if not found:
        tempNode = Node(targetState, parent = currentNode)
        currentNode.children.append(tempNode)
        currentNode.columnsToExpand.remove(moveColumn)
        currentNode = tempNode
    return currentNode

def DrawConnect4(state, isBlue):
    bluePos = 0
    redPos = 0
    if isBlue:
        bluePos = state.currentPos
        redPos = state.currentPos ^ state.mask  # opposite player, so need to flip the 1s to 0s and vice versa for all filled spaces
    else:
        bluePos = state.currentPos ^ state.mask # opposite player, so need to flip the 1s to 0s and vice versa for all filled spaces
        redPos = state.currentPos

    spaceList = []
    for i in range(HEIGHT):
        r = HEIGHT -i -1
        
        for c in range(WIDTH):
            positionMask = BOTTOM_MASKS[c] << r
            if (bluePos & positionMask) != 0:
                spaceList.append(" B")
            elif (redPos & positionMask) != 0:
                spaceList.append(" R")
            else:
                spaceList.append(" 0")
        spaceList.append("\n")
    print(''.join(spaceList))
        


WIDTH = 7
HEIGHT = 6
humanPlayer = False
randomAI = True
waitTime = 0.1
# using Pascal Pon's representation of Connect 4. A W*(H+1) bit number, with a 1 representing the current player's piece, except the topmost 1 in a column represents an empty space instead.

TOP_MASKS = [] # a 1 in the top row of specified column
BOTTOM_MASKS = [] # a 1 in the bottom row of specified column
for c in range(WIDTH):
    val = (1 << (HEIGHT-1)) << (c*(HEIGHT+1)) # makes a binary number with a 1 in the place corresponding to the top row of column c
    TOP_MASKS.append(val)

    val = 1 << (c*(HEIGHT+1)) # makes a binary number with a 1 in the place corresponding to the bottom row of column c
    BOTTOM_MASKS.append(val)

    

currentNode = Node(State(0,0))
DrawConnect4(currentNode.state, True)
finalResult = -10
while True:
    if not currentNode.isGameOverNode:
        if humanPlayer:
            while True:
                try:
                    moveColumn = int(input("Pick a column: "))
                except:
                    continue
                if (moveColumn < 0) or (moveColumn >= WIDTH) or (not CanPlay(currentNode.state, moveColumn)):
                    continue
                break
            targetState = Play(currentNode.state, moveColumn)
            currentNode = NonMCTS_Move(currentNode)
            
        elif randomAI:
            while True:
                moveColumn = random.randint(0, WIDTH-1)
                if not CanPlay(currentNode.state, moveColumn):
                    continue
                break
            targetState = Play(currentNode.state, moveColumn)
            currentNode = NonMCTS_Move(currentNode)
            sleep(waitTime)
        else:
            MCTS(currentNode)
            currentNode = MakeAMove(currentNode)
            sleep(waitTime)
        DrawConnect4(currentNode.state, False)
    else:
        finalResult = -1
        break

    if not currentNode.isGameOverNode:
        MCTS(currentNode)
        currentNode = MakeAMove(currentNode)
        if not humanPlayer:
            sleep(waitTime)
        DrawConnect4(currentNode.state, True)
    else:
        finalResult = 1
        break

if WinningBoard(currentNode.state):
    if finalResult == -1:
        print("Red won!")
    else:
        print("Blue won")
else:
    print("Draw")
