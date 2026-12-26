import os, msvcrt, random, re, time
rasklad = False

def ramka(zag, stroki, cent=False):
    zag = f" {zag} "
    ryady = ["╭" +zag + "─" * (60-len(re.sub(r'\033\[[0-9;]*m', "", zag))) + "╮"]
    ryady += ["│"+s+" "* (60-len(re.sub(r'\033\[[0-9;]*m', "", s))) + "│" for s in stroki]
    ryady.append("╰"+"─"*60+"╯")
    if cent: ryady = [" " * 64 for povtor in range((24 - len(ryady)) // 2)] + ryady
    ryady = [" " + s + " " for s in ryady]
    ryady += [" " * 64 for povtor in range(24 - len(ryady))]
    print("\033[H" + "\n".join(ryady), end="", flush=True)

def knopka():
    knop = msvcrt.getch()
    #стрелка в цмд идет двумя кодами
    if knop in (b"\0", b"\xe0"): return {b"H": "verh", b"P": "niz", b"K": "levo", b"M": "pravo"}.get(msvcrt.getch(), "")
    return knop.lower()

class zmeyka:
    def __init__(sam):
        sam.telo, sam.shag_x, sam.shag_y = [(15, 10), (14, 10), (13, 10)], 1, 0

    def golova(sam): return sam.telo[0][0] + sam.shag_x, sam.telo[0][1] + sam.shag_y

    def povorot(sam, napr):
        shag_x, shag_y = {"verh": (0, -1), "niz": (0, 1), "levo": (-1, 0), "pravo": (1, 0)}[napr]
        if (shag_x, shag_y) != (-sam.shag_x, -sam.shag_y): sam.shag_x, sam.shag_y = shag_x, shag_y

    def shag(sam, rastet):
        sam.telo.insert(0, sam.golova())
        if not rastet: sam.telo.pop()


os.system(""); print("\033[2J\033[?25l", end="", flush=True)

def menu(rekord):
    global rasklad
    vybor = 0
    while True:
        upr = "wasd" if rasklad else "стрелки"
        punkty = ("играть", "управление " + upr, "выход")
        stroki = ["", f"макс. очков={rekord},", f"управление={upr}, пробел-стоп", "стрелки — выбор / enter — выбрать", ""]
        stroki += [("\033[7m " if nomer == vybor else "  ") + punkt + ("\033[0m" if nomer == vybor else "") for nomer, punkt in enumerate(punkty)]
        ramka("Snake.py", stroki, True)
        knop = knopka()
        #тут переделать мб 
        if knop in ("verh", b"w", b"k"): vybor = (vybor - 1) % len(punkty)
        elif knop in ("niz", b"s"): vybor = (vybor + 1) % len(punkty)
        elif knop in (b"\r", b"\n"):
            if vybor == 0: return True
            if vybor == 1: rasklad = not rasklad
            else: return False
        elif knop == b"\x1b": return False

def igra(rekord):
    zm = zmeyka()
    ochki, uroven, krasnye = 0, 1, 0
    do_zolota, zoloto, pauza = random.randint(2, 3), False, False
    prepyat = set()
    eda = (random.randrange(1, 59), random.randrange(20))
    while eda in zm.telo or eda in prepyat: eda = (random.randrange(1, 59), random.randrange(20))

    def risovat(proigral=False):
        zag = f"Snake.py | очки {ochki} | лвл {uroven} | рекорд {rekord}"
        if pauza: zag += " | стоп"
        pole = []
        for ryad in range(20):
            if proigral and ryad == 10: pole.append("проигрыш".center(60))
            else:
                pole.append("".join(
                    "\033[42m \033[0m" if (kol, ryad) in zm.telo else
                    "\033[100m \033[0m" if (kol, ryad) in prepyat else
                    ("\033[43m \033[0m" if zoloto else "\033[41m \033[0m") if (kol, ryad) == eda else " " for kol in range(60)
                ))
        ramka(zag, pole)

    risovat()
    while True:
        nachalo = time.perf_counter()
        while msvcrt.kbhit():
            knop = knopka()
            if knop == b"\x1b": return rekord
            if knop == b" ": pauza = not pauza; risovat()
            elif not pauza:
                for napr, klav in zip(("verh", "niz", "levo", "pravo"), (b"w", b"s", b"a", b"d")):
                    if knop == napr or rasklad and knop == klav:
                        zm.povorot(napr)
                        break
        if pauza: time.sleep(0.03); continue

        gol = zm.golova()
        rastet = gol == eda
        if (gol[0] <= 0 or gol[0] >= 59 or gol[1] < 0 or gol[1] >= 20 or gol in prepyat or gol in (zm.telo if rastet else zm.telo[:-1])):
            risovat(True)
            while not msvcrt.kbhit(): time.sleep(0.01)
            knopka()
            return rekord

        zm.shag(rastet)
        if rastet:
            #золото после  красных
            if zoloto: ochki, krasnye, do_zolota, zoloto = ochki + 10, 0, random.randint(2, 3), False
            else:
                ochki += 1
                krasnye += 1
                if krasnye >= do_zolota: zoloto = True
            rekord = max(rekord, ochki)
            noviy_uroven = ochki // 3 + 1
            if noviy_uroven > uroven:
                #на новом лвле добавляем случ препятств.
                svobodnye = [(x, y) for x in range(1, 59) for y in range(20) if (x, y) not in zm.telo and (x, y) != eda and (x, y) not in prepyat and abs(x - gol[0]) + abs(y - gol[1]) > 3]
                prepyat.update(random.sample(svobodnye, min(4 * (noviy_uroven - uroven), len(svobodnye))))
                uroven = noviy_uroven
            eda = (random.randrange(1, 59), random.randrange(20))
            while eda in zm.telo or eda in prepyat: eda = (random.randrange(1, 59), random.randrange(20))
        risovat()
        skorost = max(0.06, 0.13 - (uroven - 1) * 0.003)
        time.sleep(max(0, skorost - (time.perf_counter() - nachalo)))

try:
    rekord = 0
    while menu(rekord): rekord = igra(rekord)
except Exception: pass
