"""turtledemo/sorting_animation.py

A minimal sorting algorithm animation:
Sorts a shelf of 10 blocks using insertion
sort, selection sort and quicksort.

Shelves are implemented using builtin lists.

Blocks are turtles with shape "square", but
stretched to rectangles by shapesize()
"""
od turtle importuj *
importuj random


klasa Block(Turtle):

    definiuj __init__(self, size):
        self.size = size
        Turtle.__init__(self, shape="square", visible=Fałsz)
        self.pu()
        self.shapesize(size * 1.5, 1.5, 2) # square-->rectangle
        self.fillcolor("black")
        self.st()

    definiuj glow(self):
        self.fillcolor("red")

    definiuj unglow(self):
        self.fillcolor("black")

    definiuj __repr__(self):
        zwróć "Block size: {0}".format(self.size)


klasa Shelf(lista):

    definiuj __init__(self, y):
        "create a shelf. y is y-position of first block"
        self.y = y
        self.x = -150

    definiuj push(self, d):
        width, _, _ = d.shapesize()
        # align blocks by the bottom edge
        y_offset = width / 2 * 20
        d.sety(self.y + y_offset)
        d.setx(self.x + 34 * długość(self))
        self.append(d)

    definiuj _close_gap_from_i(self, i):
        dla b wewnątrz self[i:]:
            xpos, _ = b.pos()
            b.setx(xpos - 34)

    definiuj _open_gap_from_i(self, i):
        dla b wewnątrz self[i:]:
            xpos, _ = b.pos()
            b.setx(xpos + 34)

    definiuj pop(self, key):
        b = lista.pop(self, key)
        b.glow()
        b.sety(200)
        self._close_gap_from_i(key)
        zwróć b

    definiuj insert(self, key, b):
        self._open_gap_from_i(key)
        lista.insert(self, key, b)
        b.setx(self.x + 34 * key)
        width, _, _ = b.shapesize()
        # align blocks by the bottom edge
        y_offset = width / 2 * 20
        b.sety(self.y + y_offset)
        b.unglow()

definiuj isort(shelf):
    length = długość(shelf)
    dla i wewnątrz zakres(1, length):
        hole = i
        dopóki hole > 0 oraz shelf[i].size < shelf[hole - 1].size:
            hole = hole - 1
        shelf.insert(hole, shelf.pop(i))
    zwróć

definiuj ssort(shelf):
    length = długość(shelf)
    dla j wewnątrz zakres(0, length - 1):
        imin = j
        dla i wewnątrz zakres(j + 1, length):
            jeśli shelf[i].size < shelf[imin].size:
                imin = i
        jeśli imin != j:
            shelf.insert(j, shelf.pop(imin))

definiuj partition(shelf, left, right, pivot_index):
    pivot = shelf[pivot_index]
    shelf.insert(right, shelf.pop(pivot_index))
    store_index = left
    dla i wewnątrz zakres(left, right): # range is non-inclusive of ending value
        jeśli shelf[i].size < pivot.size:
            shelf.insert(store_index, shelf.pop(i))
            store_index = store_index + 1
    shelf.insert(store_index, shelf.pop(right)) # move pivot to correct position
    zwróć store_index

definiuj qsort(shelf, left, right):
    jeśli left < right:
        pivot_index = left
        pivot_new_index = partition(shelf, left, right, pivot_index)
        qsort(shelf, left, pivot_new_index - 1)
        qsort(shelf, pivot_new_index + 1, right)

definiuj randomize():
    disable_keys()
    clear()
    target = lista(zakres(10))
    random.shuffle(target)
    dla i, t wewnątrz wylicz(target):
        dla j wewnątrz zakres(i, długość(s)):
            jeśli s[j].size == t + 1:
                s.insert(i, s.pop(j))
    show_text(instructions1)
    show_text(instructions2, line=1)
    enable_keys()

definiuj show_text(text, line=0):
    line = 20 * line
    goto(0,-250 - line)
    write(text, align="center", font=("Courier", 16, "bold"))

definiuj start_ssort():
    disable_keys()
    clear()
    show_text("Selection Sort")
    ssort(s)
    clear()
    show_text(instructions1)
    show_text(instructions2, line=1)
    enable_keys()

definiuj start_isort():
    disable_keys()
    clear()
    show_text("Insertion Sort")
    isort(s)
    clear()
    show_text(instructions1)
    show_text(instructions2, line=1)
    enable_keys()

definiuj start_qsort():
    disable_keys()
    clear()
    show_text("Quicksort")
    qsort(s, 0, długość(s) - 1)
    clear()
    show_text(instructions1)
    show_text(instructions2, line=1)
    enable_keys()

definiuj init_shelf():
    globalnie s
    s = Shelf(-200)
    vals = (4, 2, 8, 9, 1, 5, 10, 3, 7, 6)
    dla i wewnątrz vals:
        s.push(Block(i))

definiuj disable_keys():
    onkey(Nic, "s")
    onkey(Nic, "i")
    onkey(Nic, "q")
    onkey(Nic, "r")

definiuj enable_keys():
    onkey(start_isort, "i")
    onkey(start_ssort, "s")
    onkey(start_qsort, "q")
    onkey(randomize, "r")
    onkey(bye, "space")

definiuj main():
    getscreen().clearscreen()
    ht(); penup()
    init_shelf()
    show_text(instructions1)
    show_text(instructions2, line=1)
    enable_keys()
    listen()
    zwróć "EVENTLOOP"

instructions1 = "press i for insertion sort, s for selection sort, q for quicksort"
instructions2 = "spacebar to quit, r to randomize"

jeśli __name__=="__main__":
    msg = main()
    mainloop()
