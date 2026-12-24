"""turtledemo/clock.py

Enhanced clock-program, showing date
and time.
"""
od turtle importuj *
od datetime importuj datetime

dtfont = "TkFixedFont", 14, "bold"
current_day = Nic

definiuj jump(distanz, winkel=0):
    penup()
    right(winkel)
    forward(distanz)
    left(winkel)
    pendown()

definiuj hand(laenge, spitze):
    fd(laenge*1.15)
    rt(90)
    fd(spitze/2.0)
    lt(120)
    fd(spitze)
    lt(120)
    fd(spitze)
    lt(120)
    fd(spitze/2.0)

definiuj make_hand_shape(name, laenge, spitze):
    reset()
    jump(-laenge*0.15)
    begin_poly()
    hand(laenge, spitze)
    end_poly()
    hand_form = get_poly()
    register_shape(name, hand_form)

definiuj clockface(radius):
    reset()
    pensize(7)
    dla i wewnątrz zakres(60):
        jump(radius)
        jeśli i % 5 == 0:
            fd(25)
            jump(-radius-25)
        inaczej:
            dot(3)
            jump(-radius)
        rt(6)

definiuj display_date_time():
    globalnie current_day
    writer.clear()
    now = datetime.now()
    current_day = now.day
    writer.home()
    writer.forward(distance=65)
    writer.write(wochentag(now), align="center", font=dtfont)
    writer.back(distance=150)
    writer.write(datum(now), align="center", font=dtfont)
    writer.forward(distance=85)

definiuj setup():
    globalnie second_hand, minute_hand, hour_hand, writer
    mode("logo")
    make_hand_shape("second_hand", 125, 25)
    make_hand_shape("minute_hand",  115, 25)
    make_hand_shape("hour_hand", 90, 25)
    clockface(160)
    second_hand = Turtle()
    second_hand.shape("second_hand")
    second_hand.color("gray20", "gray80")
    minute_hand = Turtle()
    minute_hand.shape("minute_hand")
    minute_hand.color("blue1", "red1")
    hour_hand = Turtle()
    hour_hand.shape("hour_hand")
    hour_hand.color("blue3", "red3")
    dla hand wewnątrz second_hand, minute_hand, hour_hand:
        hand.resizemode("user")
        hand.shapesize(1, 1, 3)
        hand.speed(0)
    ht()
    writer = Turtle()
    writer.ht()
    writer.pu()
    writer.bk(85)
    display_date_time()

definiuj wochentag(t):
    wochentag = ["Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"]
    zwróć wochentag[t.weekday()]

definiuj datum(z):
    monat = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June",
             "July", "Aug.", "Sep.", "Oct.", "Nov.", "Dec."]
    j = z.year
    m = monat[z.month - 1]
    t = z.day
    zwróć "%s %d %d" % (m, t, j)

definiuj tick():
    t = datetime.today()
    sekunde = t.second + t.microsecond*0.000001
    minute = t.minute + sekunde/60.0
    stunde = t.hour + minute/60.0
    spróbuj:
        tracer(Fałsz)  # Terminator can occur here
        second_hand.setheading(6*sekunde)  # or here
        minute_hand.setheading(6*minute)
        hour_hand.setheading(30*stunde)
        jeśli t.day != current_day:
            display_date_time()
        tracer(Prawda)
        ontimer(tick, 100)
    wyjąwszy Terminator:
        pomiń  # turtledemo user pressed STOP

definiuj main():
    tracer(Fałsz)
    setup()
    tracer(Prawda)
    tick()
    zwróć "EVENTLOOP"

jeśli __name__ == "__main__":
    mode("logo")
    msg = main()
    wyświetl(msg)
    mainloop()
