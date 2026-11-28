# ============================================================
#  どうぶつに たべさせよう（Pyxel のタップゲーム）
# ============================================================
#
# 木になっている果物をタップすると、ぽとんと落ちて、
# 下で待っている動物が「もぐもぐ」食べます。
# 5こ食べると「おなかいっぱい！」で踊って、次の動物がやってきます。
#
# 2〜3歳の子が遊ぶことを考えて、次のように作っています。
#   - 失敗がない: どこを押しても、なにかが起きる
#   - 文字を使わない: 絵と音と動きだけで分かる
#   - 顔がある: 動物が見る・食べる・笑う・びっくりする
#   - たまに驚きがある: 草むらから小鳥が顔を出す
#
# 絵も音も、すべてこのファイルの中のコードで作っています。
# ほかのファイルはいらないので、このファイルをコピーするだけで動きます。
#
# 動かし方:
#   ブラウザ: Pyxel の Web 版（Pyxel Code Maker）にこのコードを貼って実行する
#   パソコン: pip install pyxel のあと、python main.py
#
# 「★改造ポイント」と書いてあるところは、数字や色を変えて遊べます。
# ============================================================

import math
import random

import pyxel


# ------------------------------------------------------------
# 設定（ここの数字を変えると、ゲームの感じが変わります）
# ------------------------------------------------------------

WIDTH = 160  # 画面の横の大きさ（ドット）
HEIGHT = 120  # 画面の縦の大きさ（ドット）
GROUND_Y = 100  # 地面が始まる高さ。これより下を押すと花が咲く

# ★改造ポイント: 何こ食べたら「おなかいっぱい」になるか
FULL_COUNT = 5

# ★改造ポイント: 果物の大きさ（2 なら、ドット絵を 2 倍にして表示）
FRUIT_SCALE = 2

# 果物を押したと判定する範囲（半径）。
# 小さい子は狙いがずれるので、見た目より少し広めにしている
FRUIT_HIT_R = 16

# 果物がなる場所（x, y）。3 か所
# 葉っぱと同じ緑で描いた部分が見えるように、木の葉の少し下にぶら下げる
FRUIT_SPOTS = [(36, 40), (80, 36), (124, 40)]

# 果物が落ちてから、次の果物がなるまでの時間（60 で約 1 秒）
REGROW_FRAMES = 60

# Pyxel の色の番号（よく使うものに名前をつけておく）
BLACK = 0
NAVY = 1
PURPLE = 2
GREEN = 3
BROWN = 4
WHITE = 7
RED = 8
ORANGE = 9
YELLOW = 10
LIME = 11
SKY = 12
PINK = 14
PEACH = 15


# ------------------------------------------------------------
# 果物の絵（ドット絵を文字で書く）
# ------------------------------------------------------------
# 1 文字が 1 ドットで、文字が色の番号です（0〜9 と a〜f で 16 色）。
#   0 = 透明（何も描かない）  3 = 緑  8 = 赤  9 = オレンジ  a = 黄色
#   2 = 紫  7 = 白  e = ピンク
# りんごとバナナは、最初に手で描いたドット絵をそのまま写しています。
#
# ★改造ポイント: 文字を変えると絵が変わります。新しい果物も足せます

FRUITS = {
    "りんご": [
        "00000003333000",
        "00000003333000",
        "08888033333880",
        "88888833388880",
        "88888888888880",
        "88888888888888",
        "88888888888888",
        "08888888888888",
        "08888888888888",
        "08888888888888",
        "00888888888888",
        "00888888888888",
        "00000888888000",
    ],
    "バナナ": [
        "000000aaaaaa",
        "000000aaaaaa",
        "00000000aa00",
        "0000000aaaa0",
        "000000aaaaa0",
        "000000aaaaa0",
        "00000aaaaaaa",
        "0000aaaaaaaa",
        "000aaaaaaaaa",
        "aaaaaaaaaaa0",
        "0aaaaaaaaa00",
        "00aaaaaaa000",
        "0000aaa00000",
    ],
    "みかん": [
        "000003300000",
        "000033000000",
        "000999990000",
        "009999999900",
        "099999999990",
        "099999999990",
        "999999999999",
        "999999999999",
        "099999999990",
        "099999999990",
        "009999999900",
        "000099990000",
    ],
    "ぶどう": [
        "000003000000",
        "000033000000",
        "002220222000",
        "022222222200",
        "022202220220",
        "002222222220",
        "000222022200",
        "000022222000",
        "000002220000",
        "000000200000",
    ],
    "いちご": [
        "00033333000",
        "00333333300",
        "08883338880",
        "88a88888a88",
        "88888a88888",
        "8a8888888a8",
        "08888a88880",
        "088a8888a80",
        "00888888800",
        "00088a88000",
        "00008880000",
    ],
}

# 「ここを押してね」と教える指の絵（1 = 輪郭、7 = 白）
HAND = [
    "00011000000",
    "00177100000",
    "00177100000",
    "00177111000",
    "00177777110",
    "11177777771",
    "17777777771",
    "17777777771",
    "01777777710",
    "00177777100",
    "00011111000",
]

# ★改造ポイント: 果物ごとの音（ドレミ）。c=ド d=レ e=ミ f=ファ g=ソ a=ラ b=シ
# 数字は音の高さ（大きいほど高い）。りんごとバナナは、最初に作った音です
FRUIT_SOUNDS = {
    "りんご": "c#3c#3c#3b2b2c#3e3f3f3f3",
    "バナナ": "f#2f#2f#2g2g#2g#2a2g#2b2d3",
    "みかん": "e3g3c4",
    "ぶどう": "g3b3d4",
    "いちご": "c4e4g4c4",
}


# ------------------------------------------------------------
# 動物の種類
# ------------------------------------------------------------
# ★改造ポイント: 動物を増やせます。
#   color=体の色  inner=おなかや口のまわりの色  nose=鼻の色
#   ears=耳の形（"まる" "ながい" "とがった"）  tail=しっぽ  stripes=しま模様の色  whiskers=ひげ
# 全部の動物がおなかいっぱいになったら、ゴール（みんなで踊る）
ANIMALS = [
    {"name": "くま", "color": BROWN, "inner": PEACH, "nose": NAVY,
     "ears": "まる", "tail": False, "stripes": None, "whiskers": False},
    {"name": "うさぎ", "color": WHITE, "inner": PINK, "nose": RED,
     "ears": "ながい", "tail": False, "stripes": None, "whiskers": False},
    {"name": "ねこ", "color": ORANGE, "inner": PEACH, "nose": PINK,
     "ears": "とがった", "tail": True, "stripes": BROWN, "whiskers": True},
]


# ------------------------------------------------------------
# 絵と音の準備
# ------------------------------------------------------------

def load_pictures():
    """ドット絵を、Pyxel の画像（イメージバンク 0）に書き込む。
    果物は 1 つにつき 16x16 のマスを使い、上の段に左から並べる。指の絵は下の段に置く。"""
    for i, rows in enumerate(FRUITS.values()):
        pyxel.images[0].set(i * 16, 0, rows)
    pyxel.images[0].set(0, 16, HAND)


def make_sounds():
    """ゲームで使う音を作る。
    set(音の高さ, 音色, 音量, 効果, 速さ) の順に書く。
      音色: t=やわらかい  s=ピコピコ  p=少し細い  n=ザザッ（ノイズ）
      効果: n=なし  s=すべる  v=ゆれる  f=だんだん小さく
      r は「休み」"""
    # 0〜4: 果物ごとの音（FRUIT_SOUNDS の順番）
    for i, notes in enumerate(FRUIT_SOUNDS.values()):
        pyxel.sounds[i].set(notes, "t", "6", "n", 6)
    pyxel.sounds[10].set("c3g2c3g2", "p", "5", "n", 8)  # もぐもぐ
    pyxel.sounds[11].set("c3e3g3e3g3c4", "t", "6", "n", 5)  # わらう
    pyxel.sounds[12].set("c3c4", "s", "5", "s", 8)  # びっくり（音が上にすべる）
    pyxel.sounds[13].set("g4", "t", "3", "f", 12)  # 花が咲く
    pyxel.sounds[14].set("c3e3g3c4rg3c4c4", "s", "5", "n", 10)  # おなかいっぱい
    pyxel.sounds[15].set("a4f4a4f4", "t", "4", "v", 4)  # 小鳥
    pyxel.sounds[16].set("c1", "n", "6", "f", 20)  # 花火
    pyxel.sounds[17].set("e3", "t", "4", "f", 8)  # 果物がぷるん（動物が忙しいとき）


def draw_fruit(name, cx, cy, scale=FRUIT_SCALE, rotate=0):
    """果物を、(cx, cy) が真ん中になるように描く。"""
    i = list(FRUITS).index(name)
    rows = FRUITS[name]
    w = len(rows[0])
    h = len(rows)
    # blt は「画像の一部を画面に写す」命令。最後の 0 は「0 番の色は透明にする」の意味
    # scale を使うと、真ん中を中心に拡大される
    pyxel.blt(cx - w / 2, cy - h / 2, 0, i * 16, 0, w, h, 0, rotate=rotate, scale=scale)


def draw_hand(x, y):
    """指先が (x, y) に来るように指の絵を描く。上下に動かして「トントン」と押すように見せる。"""
    tap = abs(math.sin(pyxel.frame_count * 0.15)) * 4
    pyxel.blt(x - 3, y + tap, 0, 0, 16, len(HAND[0]), len(HAND), 0)


# ------------------------------------------------------------
# 果物（木になっている → 落ちる → また生える）
# ------------------------------------------------------------

class Fruit:
    def __init__(self, x, y):
        self.home_x = x  # 木になっている場所
        self.home_y = y
        self.grow()

    def grow(self):
        """新しい果物を、小さい状態から生やす。"""
        self.name = random.choice(list(FRUITS))
        self.x = self.home_x
        self.y = self.home_y
        self.state = "なっている"  # なっている / おちている / まち
        self.size = 0.0  # 0 から FRUIT_SCALE まで、少しずつ大きくなる
        self.shake = 0  # ぷるんと揺れる残り時間
        self.timer = 0

    def is_touched(self, x, y):
        if self.state != "なっている":
            return False
        return math.hypot(x - self.x, y - self.y) <= FRUIT_HIT_R

    def drop(self):
        """落ち始める。落ちる前の場所を覚えておき、動物の口に向かって落ちる。"""
        self.state = "おちている"
        self.start_x = self.x
        self.start_y = self.y
        self.timer = 0

    def update(self, mouth_x, mouth_y):
        """毎フレームの動き。動物の口に届いたら True を返す。"""
        if self.state == "なっている":
            self.size = min(FRUIT_SCALE, self.size + 0.08)
            self.shake = max(0, self.shake - 1)

        elif self.state == "おちている":
            # t は 0（落ち始め）から 1（口に届く）まで増える
            self.timer += 1
            t = self.timer / 30
            # 横はまっすぐ、縦は t*t にすると、だんだん速く落ちて見える
            self.x = self.start_x + (mouth_x - self.start_x) * t
            self.y = self.start_y + (mouth_y - self.start_y) * t * t
            if t >= 1:
                self.state = "まち"
                self.timer = REGROW_FRAMES
                return True

        elif self.state == "まち":
            self.timer -= 1
            if self.timer <= 0:
                self.grow()
        return False

    def draw(self):
        if self.state == "まち":
            return
        # 木とつながっている茎
        if self.state == "なっている":
            pyxel.line(self.home_x, 16, self.home_x, self.home_y - 6, BROWN)
        # 揺れているときは左右に少しずらす
        wobble = math.sin(self.shake * 0.8) * 2 if self.shake > 0 else 0
        # 落ちているときはくるくる回す
        rotate = self.timer * 12 if self.state == "おちている" else 0
        draw_fruit(self.name, self.x + wobble, self.y, self.size, rotate)


# ------------------------------------------------------------
# 動物（待つ・食べる・笑う・びっくり・踊る・歩く）
# ------------------------------------------------------------

def draw_with_outline(shapes, outline):
    """図形をまとめて描き、まわりに 1 ドットの輪郭をつける。
    先に「1 ドット大きい輪郭色の図形」を全部描いてから、上に本当の色を塗る。
    こうすると、頭と耳のように重なった図形が、1 つのかたまりに見える。
    輪郭があると、ドット絵らしく、くっきりした見た目になる。"""
    # 1 回目: 輪郭（少し大きく描く）
    for s in shapes:
        if s[0] == "circ":
            _, x, y, r, col = s
            pyxel.circ(x, y, r + 1, outline)
        elif s[0] == "elli":
            _, x, y, w, h, col = s
            pyxel.elli(x - 1, y - 1, w + 2, h + 2, outline)
        elif s[0] == "tri":
            _, x1, y1, x2, y2, x3, y3, col = s
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                pyxel.tri(x1 + dx, y1 + dy, x2 + dx, y2 + dy, x3 + dx, y3 + dy, outline)
    # 2 回目: 本当の色
    for s in shapes:
        if s[0] == "circ":
            pyxel.circ(*s[1:])
        elif s[0] == "elli":
            pyxel.elli(*s[1:])
        elif s[0] == "tri":
            pyxel.tri(*s[1:])


class Animal:
    def __init__(self, kind, x=-30):
        self.kind = kind
        self.x = x  # 最初は画面の左の外にいて、歩いてくる
        self.y = 84  # 顔の真ん中の高さ
        self.jump = 0.0  # ジャンプの高さ
        self.jump_speed = 0.0
        self.eaten = []  # 食べた果物の名前（お皿に表示する）
        self.mood = "あるいてくる"
        self.mood_timer = 0
        self.blink = 0  # まばたきの残り時間
        self.look_x = 0  # 目がどっちを見ているか（-1〜1）
        self.look_y = 0

    def mouth(self):
        """口の場所。果物はここに向かって落ちる。"""
        return self.x, self.y + 7 - self.jump

    def is_full(self):
        return len(self.eaten) >= FULL_COUNT

    def is_busy(self):
        """踊ったり歩いたりしているときは、果物を食べない。"""
        return self.mood in ("おどる", "あるいてくる", "かえる")

    def is_touched(self, x, y):
        return math.hypot(x - self.x, y - (self.y - self.jump)) <= 18

    def set_mood(self, mood, frames):
        self.mood = mood
        self.mood_timer = frames

    def do_jump(self, power=2.5):
        if self.jump == 0:
            self.jump_speed = power

    def look_at(self, x, y):
        """目を (x, y) の方に向ける。小さい子は「こっちを見た！」がうれしい。"""
        dx = x - self.x
        dy = y - self.y
        dist = max(1, math.hypot(dx, dy))
        self.look_x = dx / dist
        self.look_y = dy / dist

    def eat(self, fruit_name):
        self.eaten.append(fruit_name)
        self.set_mood("もぐもぐ", 50)
        pyxel.play(1, 10)

    def update(self):
        # ジャンプ（上に飛んで、重力で戻る）
        if self.jump > 0 or self.jump_speed > 0:
            self.jump += self.jump_speed
            self.jump_speed -= 0.25
            if self.jump <= 0:
                self.jump = 0
                self.jump_speed = 0

        # まばたき（ときどき目を閉じると、生きている感じが出る）
        if self.blink > 0:
            self.blink -= 1
        elif random.random() < 0.01:
            self.blink = 6

        if self.mood_timer > 0:
            self.mood_timer -= 1

        # 気分ごとの動き
        if self.mood == "あるいてくる":
            self.x += 1
            if self.x >= WIDTH / 2:
                self.x = WIDTH / 2
                self.set_mood("にっこり", 40)
                pyxel.play(1, 11)
        elif self.mood == "もぐもぐ" and self.mood_timer == 0:
            # 食べ終わった。おなかいっぱいなら踊る、そうでなければ笑う
            if self.is_full():
                self.set_mood("おどる", 200)
                pyxel.play(3, 14)
            else:
                self.set_mood("にっこり", 40)
                self.do_jump()
                pyxel.play(1, 11)
        elif self.mood == "おどる":
            if self.mood_timer % 25 == 0:
                self.do_jump(3)
            if self.mood_timer == 0:
                self.mood = "かえる"
        elif self.mood == "かえる":
            self.x += 1.5
        elif self.mood in ("にっこり", "びっくり") and self.mood_timer == 0:
            self.mood = "まつ"

    # ---- 絵 ----

    def draw(self):
        a = ANIMALS[self.kind]
        x = self.x
        y = self.y - self.jump
        # 踊っているときは左右にゆらゆら
        if self.mood == "おどる":
            x += math.sin(pyxel.frame_count * 0.3) * 4
        col = a["color"]
        happy = self.mood in ("にっこり", "おどる")

        # 食べるほど、おなかが大きくなる
        belly = 24 + len(self.eaten) * 2
        # 歩いているときは足を交互に動かす。うれしいときは手を上げる
        step = 1 if self.mood in ("あるいてくる", "かえる") and pyxel.frame_count % 16 < 8 else 0
        arm_y = y + 4 if happy else y + 13

        # 輪郭をつけて描く部分（からだのかたち）
        shapes = [
            ("elli", x - 12, y + 25 - step, 9, 6, col),  # 左足
            ("elli", x + 3, y + 25 - (1 - step), 9, 6, col),  # 右足
            ("elli", x - belly / 2, y + 9, belly, 20, col),  # からだ
            ("elli", x - belly / 2 - 4, arm_y, 7, 10, col),  # 左手
            ("elli", x + belly / 2 - 3, arm_y, 7, 10, col),  # 右手
        ]
        if a["ears"] == "まる":
            shapes += [("circ", x - 12, y - 11, 5, col), ("circ", x + 12, y - 11, 5, col)]
        elif a["ears"] == "ながい":
            shapes += [("elli", x - 11, y - 33, 8, 24, col), ("elli", x + 3, y - 33, 8, 24, col)]
        else:  # とがった
            shapes += [
                ("tri", x - 14, y - 5, x - 12, y - 22, x - 2, y - 13, col),
                ("tri", x + 14, y - 5, x + 12, y - 22, x + 2, y - 13, col),
            ]
        if a["tail"]:
            # しっぽ（小さな丸を並べて、ゆらゆら動かす）
            sway = math.sin(pyxel.frame_count * 0.1) * 2
            for i in range(5):
                shapes.append(("circ", x + belly / 2 + 1 + i * 2, y + 22 - i * 3 + sway * i / 4, 2, col))
        shapes.append(("circ", x, y, 15, col))  # 頭（最後に描くので、いちばん手前）
        draw_with_outline(shapes, NAVY)

        # 輪郭のない、細かい部分
        inner = a["inner"]
        pyxel.elli(x - belly / 4, y + 13, belly / 2, 13, inner)  # おなか
        if a["ears"] == "まる":
            pyxel.circ(x - 12, y - 11, 2, inner)
            pyxel.circ(x + 12, y - 11, 2, inner)
        elif a["ears"] == "ながい":
            pyxel.elli(x - 9, y - 30, 4, 17, inner)
            pyxel.elli(x + 5, y - 30, 4, 17, inner)
        else:
            pyxel.tri(x - 12, y - 9, x - 11, y - 18, x - 5, y - 13, inner)
            pyxel.tri(x + 12, y - 9, x + 11, y - 18, x + 5, y - 13, inner)
        if a["stripes"]:
            # ねこのしま模様
            for dx in (-4, 0, 4):
                pyxel.line(x + dx, y - 14, x + dx, y - 10, a["stripes"])
        pyxel.elli(x - 7, y + 1, 14, 11, inner)  # 口のまわり
        pyxel.circ(x - 10, y + 3, 2, PINK)  # ほっぺ
        pyxel.circ(x + 10, y + 3, 2, PINK)
        if a["whiskers"]:
            for dy in (-1, 2):
                pyxel.line(x - 16, y + 3 + dy, x - 10, y + 4, NAVY)
                pyxel.line(x + 10, y + 4, x + 16, y + 3 + dy, NAVY)

        self.draw_eyes(x, y)
        pyxel.elli(x - 2, y + 2, 5, 3, a["nose"])  # 鼻
        self.draw_mouth(x, y)

    def draw_eyes(self, x, y):
        for ex in (x - 6, x + 6):
            ey = y - 4
            if self.mood in ("にっこり", "おどる"):
                # にっこり目（へ の字を逆さにした形）
                pyxel.line(ex - 2, ey + 1, ex, ey - 1, NAVY)
                pyxel.line(ex, ey - 1, ex + 2, ey + 1, NAVY)
            elif self.mood == "びっくり":
                pyxel.circ(ex, ey, 3, WHITE)
                pyxel.circb(ex, ey, 3, NAVY)
                pyxel.pset(ex, ey, NAVY)
            elif self.blink > 0:
                pyxel.line(ex - 2, ey, ex + 2, ey, NAVY)
            else:
                # 見ている方向に、黒目を少しずらす
                px = ex + round(self.look_x)
                py = ey + round(self.look_y)
                pyxel.elli(px - 2, py - 3, 5, 6, NAVY)
                pyxel.pset(px - 1, py - 2, WHITE)  # 目の光（あると、かわいく見える）

    def draw_mouth(self, x, y):
        my = y + 7
        if self.mood == "あける":
            pyxel.elli(x - 4, my - 2, 9, 7, RED)  # 大きく「あーん」
            pyxel.elli(x - 2, my + 2, 5, 2, PINK)  # 舌
        elif self.mood == "もぐもぐ":
            # 口を開けたり閉じたりする（6 フレームごとに切りかえ）
            if (self.mood_timer // 6) % 2 == 0:
                pyxel.elli(x - 3, my - 1, 7, 4, RED)
            else:
                pyxel.line(x - 3, my, x + 3, my, NAVY)
        elif self.mood in ("にっこり", "おどる"):
            pyxel.circ(x, my, 3, RED)
            pyxel.rect(x - 3, my - 3, 7, 3, ANIMALS[self.kind]["inner"])  # 上半分をかくして笑った口に
        elif self.mood == "びっくり":
            pyxel.circb(x, my + 1, 2, NAVY)
        else:
            # ω の形の口
            pyxel.line(x - 3, my, x - 1, my + 1, NAVY)
            pyxel.line(x - 1, my + 1, x, my, NAVY)
            pyxel.line(x, my, x + 1, my + 1, NAVY)
            pyxel.line(x + 1, my + 1, x + 3, my, NAVY)

    def draw_plates(self):
        """左下にお皿を並べて、あと何こ食べたらいいかを見せる。
        食べた果物は、お皿の上に小さく表示する。"""
        for i in range(FULL_COUNT):
            px = 9 + i * 11  # 動物と重ならないように、画面の左はしに並べる
            py = 112
            pyxel.elli(px - 5, py - 1, 11, 5, NAVY)
            pyxel.elli(px - 4, py, 9, 3, WHITE)
            if i < len(self.eaten):
                draw_fruit(self.eaten[i], px, py - 4, 0.7)


# ------------------------------------------------------------
# 小さなもの（花・キラキラ・小鳥）
# ------------------------------------------------------------

class Spark:
    """キラキラや花火の粒。"""

    def __init__(self, x, y, col, speed=2.0, gravity=0.08):
        angle = random.uniform(0, math.pi * 2)
        s = random.uniform(0.5, speed)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * s
        self.vy = math.sin(angle) * s
        self.gravity = gravity
        self.col = col
        self.life = random.randint(20, 40)

    def update(self):
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self):
        if self.life > 10:
            pyxel.circ(self.x, self.y, 1, self.col)
        else:
            pyxel.pset(self.x, self.y, self.col)


class Flower:
    """地面を押すと咲く花。"""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.col = random.choice([RED, PINK, YELLOW, WHITE, PURPLE])
        self.size = 0.0

    def update(self):
        self.size = min(3, self.size + 0.2)

    def draw(self):
        pyxel.line(self.x, self.y, self.x, self.y - self.size * 2, GREEN)
        top = self.y - self.size * 2
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            pyxel.circ(self.x + dx * self.size, top + dy * self.size, self.size * 0.7, self.col)
        pyxel.circ(self.x, top, self.size * 0.5, YELLOW)


class Bird:
    """ときどき草むらから顔を出す小鳥（いないいないばあ）。"""

    BUSH_X = 140  # 草むらの場所

    def __init__(self):
        self.reset()

    def reset(self):
        self.state = "かくれる"  # かくれる / のぞく / とぶ
        self.timer = random.randint(300, 600)  # 次に顔を出すまで（5〜10 秒）
        self.x = self.BUSH_X
        self.y = GROUND_Y + 2
        self.peek = 0.0  # どれだけ顔を出しているか（0〜10）

    def is_touched(self, x, y):
        return self.state == "のぞく" and math.hypot(x - self.x, y - self.y) <= 12

    def fly_away(self):
        self.state = "とぶ"
        pyxel.play(2, 15)

    def update(self):
        if self.state == "かくれる":
            self.peek = max(0, self.peek - 0.5)
            self.timer -= 1
            if self.timer <= 0:
                self.state = "のぞく"
                self.timer = 240  # 4 秒たったら、またかくれる
        elif self.state == "のぞく":
            self.peek = min(10, self.peek + 0.5)
            self.timer -= 1
            if self.timer <= 0:
                self.reset()
        elif self.state == "とぶ":
            self.x -= 1.5
            self.y -= 1.2
            if self.y < -10:
                self.reset()

    def draw(self):
        if self.state == "とぶ":
            x, y = self.x, self.y
        else:
            x, y = self.x, self.y - self.peek
        if self.state == "かくれる" and self.peek == 0:
            return
        pyxel.circ(x, y, 5, YELLOW)  # からだ
        pyxel.tri(x - 6, y, x - 9, y - 2, x - 9, y + 2, ORANGE)  # くちばし
        pyxel.pset(x - 2, y - 2, BLACK)  # 目
        if self.state == "とぶ":
            # はばたき（羽を上下させる）
            wing = -4 if pyxel.frame_count % 8 < 4 else 2
            pyxel.tri(x, y, x + 6, y + wing, x + 2, y + 1, ORANGE)


# ------------------------------------------------------------
# ゲーム全体
# ------------------------------------------------------------

class Game:
    def __init__(self):
        pyxel.init(WIDTH, HEIGHT, title="どうぶつに たべさせよう", fps=60)
        pyxel.mouse(True)  # マウスの矢印を見せる（タッチでも同じように動く）
        load_pictures()
        make_sounds()
        self.reset()
        pyxel.run(self.update, self.draw)

    def reset(self):
        """最初の状態にもどす（ゴールのあと、もう一度遊ぶときにも使う）。"""
        self.scene = "スタート"  # スタート / あそぶ / ゴール
        self.fruits = [Fruit(x, y) for x, y in FRUIT_SPOTS]
        self.animal_kind = 0
        self.animal = Animal(self.animal_kind)
        self.party = []  # ゴールで踊る動物たち
        self.party_timer = 0
        self.bird = Bird()
        self.flowers = []
        self.sparks = []
        self.idle = 0  # 何も押さずにいる時間。長くなったら指のヒントを出す

    # ---- タップされたとき ----

    def on_tap(self, x, y):
        """押された場所によって、何が起きるかを決める。
        上から順に調べて、最初に当てはまったものだけが反応する。"""
        self.idle = 0  # 押したので、ヒントを出すまでの時間を最初から数え直す
        if self.bird.is_touched(x, y):
            self.bird.fly_away()
            self.add_sparks(x, y, YELLOW, 8)
            return

        for fruit in self.fruits:
            if fruit.is_touched(x, y):
                if self.animal.is_busy():
                    # 動物が忙しいときは、果物がぷるんと揺れるだけ
                    fruit.shake = 20
                    pyxel.play(0, 17)
                else:
                    fruit.drop()
                    self.animal.set_mood("あける", 999)  # 落ちてくる間、口をあけて待つ
                    pyxel.play(0, list(FRUITS).index(fruit.name))
                return

        if self.animal.is_touched(x, y):
            # 毎回少し違う反応にすると、何度も押したくなる
            if random.random() < 0.6:
                self.animal.set_mood("にっこり", 40)
                self.animal.do_jump()
                pyxel.play(1, 11)
            else:
                self.animal.set_mood("びっくり", 30)
                self.animal.do_jump(1.5)
                pyxel.play(1, 12)
            return

        self.tap_background(x, y)

    def tap_background(self, x, y):
        if y >= GROUND_Y:
            # 地面を押すと花が咲く（多くなりすぎたら、古い花から消す）
            self.flowers.append(Flower(x, y + 4))
            if len(self.flowers) > 15:
                self.flowers.pop(0)
        else:
            # 空を押すとキラキラ
            self.add_sparks(x, y, random.choice([WHITE, YELLOW, PINK]), 10)
        pyxel.play(2, 13)

    def add_sparks(self, x, y, col, count, speed=2.0, gravity=0.08):
        for _ in range(count):
            self.sparks.append(Spark(x, y, col, speed, gravity))

    def add_fireworks(self):
        fx = random.randint(20, WIDTH - 20)
        fy = random.randint(45, 70)
        self.add_sparks(fx, fy, random.choice([RED, YELLOW, PINK, WHITE, LIME]), 24, 2.5, 0.03)
        pyxel.play(3, 16)

    # ---- 毎フレームの動き ----

    def update(self):
        tapped = pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT)  # 画面のタッチもこれで分かる
        x, y = pyxel.mouse_x, pyxel.mouse_y

        if self.scene == "スタート":
            # どこかを押したら始まる
            # （ブラウザは、一度画面を押すまで音を鳴らせないため、この画面を挟んでいる）
            if tapped:
                self.scene = "あそぶ"
                pyxel.play(1, 11)
                self.add_sparks(WIDTH / 2, HEIGHT / 2, RED, 20)
        elif self.scene == "あそぶ":
            self.update_play(tapped, x, y)
        elif self.scene == "ゴール":
            self.update_goal(tapped, x, y)
        self.update_sparks()

    def update_play(self, tapped, x, y):
        self.idle += 1
        if tapped:
            self.on_tap(x, y)

        # 果物の動き。口に届いたら、動物が食べる
        mouth_x, mouth_y = self.animal.mouth()
        falling = None
        for fruit in self.fruits:
            if fruit.update(mouth_x, mouth_y):
                self.animal.eat(fruit.name)
                self.add_sparks(mouth_x, mouth_y, WHITE, 6, 1.5)
            if fruit.state == "おちている":
                falling = fruit

        # 動物の目は、落ちてくる果物か、押した場所を見る
        if falling:
            self.animal.look_at(falling.x, falling.y)
        elif tapped:
            self.animal.look_at(x, y)

        self.animal.update()

        # おなかいっぱいで踊っている間は、花火を上げる
        if self.animal.mood == "おどる" and self.animal.mood_timer % 30 == 0:
            self.add_fireworks()

        # 動物が画面の右に帰ったら、次の動物を呼ぶ。全員食べ終わったらゴール
        if self.animal.mood == "かえる" and self.animal.x > WIDTH + 30:
            self.animal_kind += 1
            if self.animal_kind < len(ANIMALS):
                self.animal = Animal(self.animal_kind)
            else:
                self.start_goal()

        self.bird.update()
        for flower in self.flowers:
            flower.update()

    def start_goal(self):
        """ゴール: みんながそろって踊る。"""
        self.scene = "ゴール"
        self.party_timer = 360  # 6 秒
        self.party = []
        count = len(ANIMALS)
        for i in range(count):
            # 動物を横に等間隔で並べる
            animal = Animal(i, x=WIDTH * (i + 1) / (count + 1))
            animal.set_mood("おどる", 9999)
            animal.eaten = ["りんご"] * FULL_COUNT  # みんなおなかいっぱい
            self.party.append(animal)
        pyxel.play(3, 14)

    def update_goal(self, tapped, x, y):
        if tapped:
            self.tap_background(x, y)
        for animal in self.party:
            animal.update()
        self.party_timer -= 1
        if self.party_timer % 15 == 0:
            self.add_fireworks()
        if self.party_timer % 120 == 0:
            pyxel.play(1, 14)
        if self.party_timer <= 0:
            self.reset()  # スタート画面にもどって、もう一度遊べる

    def update_sparks(self):
        for spark in self.sparks:
            spark.update()
        # 寿命が終わった粒を消す
        self.sparks = [s for s in self.sparks if s.life > 0]

    # ---- 毎フレームの描画 ----

    def draw(self):
        self.draw_background()

        if self.scene == "スタート":
            # 大きなりんごが、ぽよんぽよんとはねる。指が「押してね」と教える
            bounce = abs(math.sin(pyxel.frame_count * 0.08)) * 10
            draw_fruit("りんご", WIDTH / 2, HEIGHT / 2 - bounce, 4)
            draw_hand(WIDTH / 2 + 8, HEIGHT / 2 + 20)

        elif self.scene == "あそぶ":
            for flower in self.flowers:
                flower.draw()
            self.bird.draw()
            self.draw_bush()  # 小鳥より後に描くと、小鳥が草むらのうしろにかくれる
            self.animal.draw()
            self.animal.draw_plates()
            for fruit in self.fruits:
                fruit.draw()
            # 最初の 1 こを食べる前と、しばらく何も押さないときは、指でヒントを出す
            hint = len(self.animal.eaten) == 0 and self.animal_kind == 0
            if (hint or self.idle > 300) and not self.animal.is_busy():
                ready = [f for f in self.fruits if f.state == "なっている"]
                if ready:
                    f = ready[len(ready) // 2]
                    draw_hand(f.x, f.y + 10)

        elif self.scene == "ゴール":
            for flower in self.flowers:
                flower.draw()
            self.draw_bush()
            for animal in self.party:
                animal.draw()

        for spark in self.sparks:
            spark.draw()

    def draw_background(self):
        pyxel.cls(SKY)  # 空
        pyxel.rect(0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y, LIME)  # 地面
        # 木の幹と、もこもこの葉っぱ
        pyxel.rect(8, 20, 8, GROUND_Y - 20, BROWN)
        for cx, cy, r in ((10, -2, 22), (45, -6, 24), (80, -8, 24), (115, -6, 24), (150, -2, 22)):
            pyxel.circ(cx, cy, r, GREEN)

    def draw_bush(self):
        bx = Bird.BUSH_X
        for dx, r in ((-8, 7), (0, 9), (8, 7)):
            pyxel.circ(bx + dx, GROUND_Y + 4, r, GREEN)


# ゲームを始める
Game()
