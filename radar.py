import random
import turtle as t

BACKGROUND = (13, 13, 13)
PAPER = (232, 228, 217)
GREY = (90, 86, 80)
RED = (239, 90, 76)

RADAR_SIZE = 250
RING_RADII = (80, 160, 240)
ALERT_SCORE = 100

BEAM_STEP = 3
TRAIL_LENGTH = 8
MIN_GLOW = 0.12
FLASH_FADE = 0.96
PING_LIFE = 25

LABEL_FONT = ("Courier", 8, "normal")
STATUS_FONT = ("Courier", 10, "normal")
TITLE_FONT = ("Courier", 14, "bold")


def blend(color, strength):
    """Returns color faded towards the background. strength 1.0 = full color, 0.0 = background."""
    red = int(BACKGROUND[0] + (color[0] - BACKGROUND[0]) * strength)
    green = int(BACKGROUND[1] + (color[1] - BACKGROUND[1]) * strength)
    blue = int(BACKGROUND[2] + (color[2] - BACKGROUND[2]) * strength)
    return red, green, blue


def ip_angle(ip):
    """Turns the last number of an IP address into an angle on the radar."""
    return int(ip.split(".")[-1]) / 256 * 360


class Radar:
    """Live threat radar. It only draws: the scan session tells it what to show."""

    def __init__(self):
        """Opens the window and draws the parts of the radar that never move."""
        self.screen = t.Screen()
        self.screen.title("WAYNETECH // THREAT RADAR")
        self.screen.setup(width=620, height=660)
        t.colormode(255)
        self.screen.bgcolor(BACKGROUND)
        self.screen.tracer(0)

        self.background_pen = self.new_pen()
        self.beam_pen = self.new_pen()
        self.blip_pen = self.new_pen()
        self.status_pen = self.new_pen()
        self.helper = self.new_pen()

        self.beam_angle = 90
        self.blips = {}
        self.pings = []
        self.status = ""
        self.click_handler = None

        self.draw_background()

    def new_pen(self):
        """Returns an invisible turtle that draws instantly."""
        pen = t.Turtle()
        pen.hideturtle()
        pen.penup()
        pen.speed("fastest")
        return pen

    def position(self, angle, distance):
        """Returns the (x, y) point at a given angle and distance from the centre."""
        self.helper.goto(0, 0)
        self.helper.setheading(angle)
        self.helper.forward(distance)
        return self.helper.xcor(), self.helper.ycor()

    def draw_background(self):
        """Draws rings, the dashed crosshair and the captions."""
        pen = self.background_pen
        pen.color(GREY)

        for radius in RING_RADII:
            pen.goto(0, -radius)
            pen.setheading(0)
            pen.pendown()
            pen.circle(radius)
            pen.penup()

        self.draw_dashed_line((-RADAR_SIZE, 0), (RADAR_SIZE, 0))
        self.draw_dashed_line((0, -RADAR_SIZE), (0, RADAR_SIZE))

        pen.color(PAPER)
        pen.goto(0, RADAR_SIZE + 25)
        pen.write("W A Y N E T E C H   //   T H R E A T   R A D A R", align="center", font=TITLE_FONT)
        pen.color(GREY)
        pen.goto(0, -RADAR_SIZE - 62)
        pen.write("CLICK TO END THE SESSION", align="center", font=LABEL_FONT)

    def draw_dashed_line(self, start, end):
        """Draws a dashed line between two (x, y) points."""
        pen = self.background_pen
        pen.goto(start)
        pen.setheading(pen.towards(end))
        for _ in range(int(pen.distance(end) // 20)):
            pen.pendown()
            pen.forward(10)
            pen.penup()
            pen.forward(10)

    def add_threat(self, ip, score):
        """Shows a blocked IP. The higher its score, the further out and bigger the dot."""
        angle = ip_angle(ip)
        x, y = self.position(angle, min(score * 2, RADAR_SIZE - 10))
        size = min(8 + score // 10, 30)
        color = RED if score >= ALERT_SCORE else PAPER
        self.blips[ip] = [x, y, angle, size, color, 1.0]

    def add_ping(self, ip):
        """Shows a safe packet as a tiny grey dot that quickly fades away."""
        x, y = self.position(ip_angle(ip), random.randint(30, RADAR_SIZE - 20))
        self.pings.append([x, y, PING_LIFE])

    def set_status(self, text):
        """Sets the status line shown under the radar."""
        self.status = text

    def draw_beam(self):
        """Draws the beam with a fading trail behind it."""
        pen = self.beam_pen
        pen.clear()
        for step in range(TRAIL_LENGTH, -1, -1):
            strength = 1 - step / (TRAIL_LENGTH + 1)
            pen.color(blend(PAPER, strength * 0.6))
            pen.pensize(2 if step == 0 else 1)
            pen.goto(0, 0)
            pen.setheading(self.beam_angle + step * BEAM_STEP)
            pen.pendown()
            pen.forward(RADAR_SIZE - 10)
            pen.penup()

    def draw_blips(self):
        """Draws pings and threats. A threat glows when it appears and when the beam passes it."""
        pen = self.blip_pen
        pen.clear()

        still_visible = []
        for ping in self.pings:
            pen.goto(ping[0], ping[1])
            pen.dot(4, blend(GREY, ping[2] / PING_LIFE))
            ping[2] -= 1
            if ping[2] > 0:
                still_visible.append(ping)
        self.pings = still_visible

        for ip in self.blips:
            blip = self.blips[ip]
            x, y, angle, size, color, flash = blip
            beam_glow = 1 - ((angle - self.beam_angle) % 360) / 300
            glow = max(MIN_GLOW, beam_glow, flash)
            blip[5] = flash * FLASH_FADE

            pen.goto(x, y)
            pen.dot(size, blend(color, glow))
            if glow > 0.4:
                pen.color(blend(color, glow))
                pen.goto(x + size / 2 + 4, y - 4)
                pen.write(ip, font=LABEL_FONT)

    def draw_status(self):
        """Draws the status line under the radar."""
        self.status_pen.clear()
        self.status_pen.color(PAPER)
        self.status_pen.goto(0, -RADAR_SIZE - 42)
        self.status_pen.write(self.status, align="center", font=STATUS_FONT)

    def draw_frame(self):
        """Draws one animation frame. Returns False if the window has been closed."""
        try:
            self.beam_angle = (self.beam_angle - BEAM_STEP) % 360
            self.draw_beam()
            self.draw_blips()
            self.draw_status()
            self.screen.update()
            return True
        except t.Terminator:
            return False

    def ask_text(self, title, prompt):
        """Shows a text dialog. Returns the answer, or None if cancelled."""
        try:
            return self.screen.textinput(title, prompt)
        except t.Terminator:
            return None

    def ask_number(self, title, prompt, default, minval, maxval):
        """Shows a number dialog. Returns the number, or None if cancelled."""
        try:
            return self.screen.numinput(title, prompt, default=default, minval=minval, maxval=maxval)
        except t.Terminator:
            return None

    def after(self, milliseconds, function):
        """Calls function after the given number of milliseconds."""
        self.screen.ontimer(function, milliseconds)

    def on_click(self, function):
        """Calls function when the radar window is clicked."""
        self.click_handler = function
        self.screen.onclick(self.handle_click)

    def handle_click(self, x, y):
        """Passes a click on to the registered function."""
        self.click_handler()

    def mainloop(self):
        """Keeps the window open until it is closed."""
        self.screen.mainloop()

    def close(self):
        """Closes the window (safe to call more than once)."""
        try:
            self.screen.bye()
        except t.Terminator:
            pass
