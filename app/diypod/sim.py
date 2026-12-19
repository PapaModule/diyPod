"""Symulator na Maca: okno zamiast ekranu, klawiatura i kółko myszy zamiast kółka."""
import tkinter

from PIL import Image, ImageTk

from diypod.fake import FakePlayer, FakeSystem
from diypod.menu import Event, Menu, NowView
from diypod.render import render

KEYS = {"<Return>": Event.SELECT, "<Left>": Event.PREV, "<Right>": Event.NEXT, "<space>": Event.PLAY}
TICK_MS = 500


def rotation(up: bool, view) -> Event:
    """W górę: poprzedni wiersz, ale głośniej. Na urządzeniu głośniej to zawsze obrót w prawo."""
    return Event.CW if up == isinstance(view, NowView) else Event.CCW


def build(root: tkinter.Tk) -> Menu:
    player = FakePlayer()
    menu = Menu(player, FakeSystem())
    label = tkinter.Label(root, borderwidth=0)
    label.pack()

    def draw():
        img = render(menu.view()) if menu.awake else Image.new("RGB", (320, 240))
        label.image = ImageTk.PhotoImage(img.resize((640, 480), Image.Resampling.NEAREST))
        label.configure(image=label.image)

    def send(event):
        menu.handle(event)
        draw()

    def tick():
        if player.playing:
            player.elapsed += TICK_MS / 1000
        menu.tick()
        draw()
        root.after(TICK_MS, tick)

    held = False

    def back(pressed):
        nonlocal held
        if pressed and not held:  # system powtarza przytrzymany klawisz, kółko nie
            send(Event.BACK)
        elif not pressed:
            send(Event.BACK_RELEASE)
        held = pressed

    root.bind("<KeyPress-Escape>", lambda _: back(True))
    root.bind("<KeyRelease-Escape>", lambda _: back(False))
    for key, event in KEYS.items():
        root.bind(key, lambda _, event=event: send(event))
    root.bind("<Up>", lambda _: send(rotation(True, menu.view())))
    root.bind("<Down>", lambda _: send(rotation(False, menu.view())))
    root.bind("<MouseWheel>", lambda e: send(rotation(e.delta > 0, menu.view())))
    root.title("diyPod – strzałki, Enter, Esc, spacja")
    tick()
    return menu


if __name__ == "__main__":
    window = tkinter.Tk()
    build(window)
    window.mainloop()
