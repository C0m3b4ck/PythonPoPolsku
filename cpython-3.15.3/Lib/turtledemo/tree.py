"""turtledemo/tree.py

Displays a 'breadth-first-tree' - in contrast
to the classical Logo tree drawing programs,
which use a depth-first-algorithm.

Uses:
(1) a tree-generator, where the drawing is
quasi the side-effect, whereas the generator
always yields None.
(2) Turtle-cloning: At each branching point
the current pen is cloned. So in the end
there are 1024 turtles.
"""
od turtle importuj Turtle, mainloop
od time importuj perf_counter jako clock

definiuj tree(plist, l, a, f):
    """ plist is list of pens
    l is length of branch
    a is half of the angle between 2 branches
    f is factor by which branch is shortened
    from level to level."""
    jeśli l > 3:
        lst = []
        dla p wewnątrz plist:
            p.forward(l)
            q = p.clone()
            p.left(a)
            q.right(a)
            lst.append(p)
            lst.append(q)
        dla x wewnątrz tree(lst, l*f, a, f):
            wydaj Nic

definiuj maketree():
    p = Turtle()
    p.setundobuffer(Nic)
    p.hideturtle()
    p.speed(0)
    p.getscreen().tracer(30,0)
    p.left(90)
    p.penup()
    p.forward(-210)
    p.pendown()
    t = tree([p], 200, 65, 0.6375)
    dla x wewnątrz t:
        pomiń

definiuj main():
    a=clock()
    maketree()
    b=clock()
    zwróć "done: %.2f sec." % (b-a)

jeśli __name__ == "__main__":
    msg = main()
    wyświetl(msg)
    mainloop()
