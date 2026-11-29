# ============================================================
#  どうぶつに たべさせよう（Pyxel のタップゲーム）
# ============================================================
#
# 【どんなゲーム？】
#   動物の頭の上の「ふきだし」に、食べたい果物が出ます。
#   木から同じ果物を探してタップすると、ぽとんと落ちて「もぐもぐ」食べます。
#   ちがう果物を押すと、動物が首をふって「それじゃないよ」と教えてくれます。
#   5こ食べると「おなかいっぱい！」で踊って、次の動物がやってきます。
#   くま・うさぎ・ねこの 3 匹ともおなかいっぱいにしたら、ゴール（みんなで踊る）です。
#
#   1歳半〜3歳の子が、おうちの人と一緒に遊ぶことを考えて、次のように作っています。
#     - 見れば分かる: ふきだしの果物を見て「りんご どれかな？」と声をかけられる
#     - 失敗がない: どこを押しても、なにかが起きる。ちがう果物でも怒られない
#     - 文字を使わない: 絵と音と動きだけで分かる
#     - 顔がある: 動物が見る・食べる・笑う・びっくりする
#     - たまに驚きがある: 草むらから小鳥が顔を出す
#
# 【動かし方】
#   ブラウザで動かす（インストールはいりません）
#     1. Pyxel Code Maker を開く  https://kitao.github.io/pyxel/wasm/code-maker/
#     2. このファイルの中身を全部コピーして、貼り付ける
#     3. 実行ボタンを押す
#
#   パソコンで動かす（Python が入っている場合）
#     1. ターミナルで  pip install pyxel
#     2. このファイルがあるフォルダで  python main.py
#     3. 終わるときは Esc キー
#
# 【改造してみよう】
#   「★改造ポイント」と書いてあるところは、数字や色を変えて遊べます。
#   絵も音も、すべてこのファイルの中に書いてあります。
#
# 【読む順番】
#   1. 設定        … ゲームの数字や色
#   2. 絵と音のデータ … 果物・指のドット絵、音
#   3. 絵と音の準備  … データを Pyxel に読み込む
#   4. 果物・動物・花・キラキラ・小鳥 … 画面に出てくるもの（1 つずつクラスにしている）
#   5. ゲーム全体   … タップされたら何が起きるか、場面の切りかえ
# ============================================================

import math
import random

import pyxel


# ============================================================
# 1. 設定（ここの数字を変えると、ゲームの感じが変わります）
# ============================================================

WIDTH = 160  # 画面の横の大きさ（ドット）
HEIGHT = 120  # 画面の縦の大きさ（ドット）
GROUND_Y = 100  # 地面が始まる高さ。これより下を押すと花が咲く

# ★改造ポイント: 何こ食べたら「おなかいっぱい」になるか
FULL_COUNT = 5

# ★改造ポイント: 果物の大きさ（2 なら、ドット絵を 2 倍にして表示）
FRUIT_SCALE = 2

# 果物を押したと判定する範囲（半径）。
# 小さい子は狙いがずれるので、見た目より少し広めにしている
FRUIT_TOUCH_RANGE = 16

# 果物がなる場所（x, y）。3 か所。木の葉っぱの少し下にぶら下げる
FRUIT_SPOTS = [(36, 40), (80, 36), (124, 40)]

# 時間はすべて「フレーム」で数える。このゲームは 1 秒に 60 フレーム
FPS = 60
REGROW_TIME = 60  # 果物が落ちてから、次の果物がなるまで（1 秒）
HINT_TIME = 300  # 何も押さずにこれだけたつと、指のヒントを出す（5 秒）
GOAL_TIME = 360  # ゴールで踊る長さ（6 秒）

# Pyxel の色の番号（16 色）に名前をつけておく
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

OUTLINE = NAVY  # 動物の輪郭の色


# ============================================================
# 2. 絵と音のデータ
# ============================================================

# ------------------------------------------------------------
# 果物（ドット絵と、タップしたときの音）
# ------------------------------------------------------------
# 絵は 1 文字が 1 ドットで、文字が色の番号です（0〜9 と a〜f で 16 色）。
#   0 = 透明（何も描かない）  1 = 紺（ふちどり）  2 = 紫  3 = 緑  4 = 茶色
#   6 = 水色（光っているところ）  8 = 赤  9 = オレンジ  a = 黄色  e = ピンク
# 音は c=ド d=レ e=ミ f=ファ g=ソ a=ラ b=シ。数字は音の高さ（大きいほど高い）。
# りんごとバナナの音、バナナの絵は、最初に手で描いたものをそのまま写しています。
# りんごとぶどうは「ひと目で分かる」ように描き直しました
#   （りんご: 軸・へこみ・光 / ぶどう: 粒を 1 つずつ紺でふちどり）。
#
# ★改造ポイント: 絵や音を変えたり、新しい果物を足したりできます
#   （絵は 16x16 ドットまで）

FRUITS = {
    "りんご": {
        "sound": "c#3c#3c#3b2b2c#3e3f3f3f3",
        "picture": [
            "00000004000000",
            "00000004033000",
            "00000040333300",
            "00888804088800",
            "08888888888880",
            "88ee8888888882",
            "8ee88888888882",
            "8e888888888882",
            "88888888888822",
            "88888888888822",
            "08888888888220",
            "00888888882200",
            "00088820222000",
        ],
    },
    "バナナ": {
        "sound": "f#2f#2f#2g2g#2g#2a2g#2b2d3",
        "picture": [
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
    },
    "みかん": {
        "sound": "e3g3c4",
        "picture": [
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
    },
    "ぶどう": {
        "sound": "g3b3d4",
        "picture": [
            "0000004033000",
            "0000004330000",
            "0000004000000",
            "0111011101110",
            "1622162216221",
            "1222122212221",
            "1222122212221",
            "0111111111110",
            "0016221622100",
            "0012221222100",
            "0012221222100",
            "0001111111000",
            "0000162210000",
            "0000122210000",
            "0000122210000",
            "0000011100000",
        ],
    },
    "いちご": {
        "sound": "c4e4g4c4",
        "picture": [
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
    },
}

# 「ここを押してね」と教える指の絵（1 = 輪郭、7 = 白）
HAND_PICTURE = [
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

# ------------------------------------------------------------
# 動物の種類
# ------------------------------------------------------------
# ★改造ポイント: 動物を増やせます。順番に登場して、全員おなかいっぱいでゴール
#   color    = 体の色            inner = おなかや口のまわりの色   nose = 鼻の色
#   ears     = 耳の形（"まる" "ながい" "とがった"）
#   tail     = しっぽがあるか（True / False）
#   stripes  = しま模様の色（なければ None）   whiskers = ひげがあるか
ANIMALS = [
    {"name": "くま", "color": BROWN, "inner": PEACH, "nose": NAVY,
     "ears": "まる", "tail": False, "stripes": None, "whiskers": False},
    {"name": "うさぎ", "color": WHITE, "inner": PINK, "nose": RED,
     "ears": "ながい", "tail": False, "stripes": None, "whiskers": False},
    {"name": "ねこ", "color": ORANGE, "inner": PEACH, "nose": PINK,
     "ears": "とがった", "tail": True, "stripes": BROWN, "whiskers": True},
]

# ------------------------------------------------------------
# 音
# ------------------------------------------------------------
# notes  = 音の高さ（ドレミ）。r は「休み」
# tone   = 音色   t=やわらかい  s=ピコピコ  p=少し細い  n=ザザッ（ノイズ）
# volume = 音の大きさ（0〜7）
# effect = 効果   n=なし  s=音がすべる  v=ゆれる  f=だんだん小さく
# speed  = 速さ（数字が大きいほど、ゆっくり）
# channel = 鳴らす場所（0〜3）。同じ場所で鳴らすと、前の音は止まる。
#           ちがう場所なら、同時に鳴らせる
#
# ★改造ポイント: 音を変えてみよう
SOUNDS = {
    "もぐもぐ": {"notes": "c3g2c3g2", "tone": "p", "volume": "5", "effect": "n", "speed": 8, "channel": 1},
    "わらう": {"notes": "c3e3g3e3g3c4", "tone": "t", "volume": "6", "effect": "n", "speed": 5, "channel": 1},
    "びっくり": {"notes": "c3c4", "tone": "s", "volume": "5", "effect": "s", "speed": 8, "channel": 1},
    "いやいや": {"notes": "e3c3e3c3", "tone": "t", "volume": "4", "effect": "n", "speed": 7, "channel": 1},
    "おなかいっぱい": {"notes": "c3e3g3c4rg3c4c4", "tone": "s", "volume": "5", "effect": "n", "speed": 10, "channel": 3},
    "はなび": {"notes": "c1", "tone": "n", "volume": "6", "effect": "f", "speed": 20, "channel": 3},
    "ぷるん": {"notes": "e3", "tone": "t", "volume": "4", "effect": "f", "speed": 8, "channel": 0},
    "きらきら": {"notes": "g4", "tone": "t", "volume": "3", "effect": "f", "speed": 12, "channel": 2},
    "ことり": {"notes": "a4f4a4f4", "tone": "t", "volume": "4", "effect": "v", "speed": 4, "channel": 2},
}
FRUIT_SOUND_CHANNEL = 0  # 果物の音を鳴らす場所


# ============================================================
# 3. 絵と音の準備
# ============================================================
# Pyxel では、絵は「イメージバンク」、音は「サウンド」という入れ物に入れてから使う。

FRUIT_NAMES = list(FRUITS)  # ["りんご", "バナナ", ...]。果物の並び順
HAND_IMAGE_Y = 16  # 指の絵をイメージバンクのどこに置くか（果物の 1 段下）
sound_numbers = {}  # 音の名前 → サウンドの番号（make_sounds で作る）


def load_pictures():
    """ドット絵を、イメージバンク 0 に書き込む。
    果物は 1 つにつき 16x16 のマスを使い、上の段に左から並べる。指の絵は下の段に置く。"""
    for i, name in enumerate(FRUIT_NAMES):
        pyxel.images[0].set(i * 16, 0, FRUITS[name]["picture"])
    pyxel.images[0].set(0, HAND_IMAGE_Y, HAND_PICTURE)


def make_sounds():
    """音のデータを、サウンド 0 番から順番に入れる。"""
    all_sounds = {}
    for name in FRUIT_NAMES:
        all_sounds[name] = {"notes": FRUITS[name]["sound"], "tone": "t", "volume": "6",
                            "effect": "n", "speed": 6}
    all_sounds.update(SOUNDS)

    for number, (name, s) in enumerate(all_sounds.items()):
        pyxel.sounds[number].set(s["notes"], s["tone"], s["volume"], s["effect"], s["speed"])
        sound_numbers[name] = number


def play_sound(name):
    """名前で音を鳴らす。例: play_sound("わらう")"""
    if name in FRUITS:
        channel = FRUIT_SOUND_CHANNEL
    else:
        channel = SOUNDS[name]["channel"]
    pyxel.play(channel, sound_numbers[name])


def draw_fruit(name, center_x, center_y, scale=FRUIT_SCALE, rotate=0):
    """果物を、(center_x, center_y) が真ん中になるように描く。"""
    picture = FRUITS[name]["picture"]
    w = len(picture[0])
    h = len(picture)
    u = FRUIT_NAMES.index(name) * 16  # イメージバンクのどこにあるか
    # blt は「イメージバンクの一部を、画面に写す」命令
    #   最後から 3 つめの 0 は「0 番の色は透明にする」という意味
    #   scale を使うと、絵の真ん中を中心に拡大される
    pyxel.blt(center_x - w / 2, center_y - h / 2, 0, u, 0, w, h, 0, rotate=rotate, scale=scale)


def draw_hand(tip_x, tip_y):
    """指先が (tip_x, tip_y) に来るように指を描く。上下に動かして「トントン」と押して見せる。"""
    tap = abs(math.sin(pyxel.frame_count * 0.15)) * 4
    pyxel.blt(tip_x - 3, tip_y + tap, 0, 0, HAND_IMAGE_Y, len(HAND_PICTURE[0]), len(HAND_PICTURE), 0)


# 輪郭つきで図形を描く関数。
# 先に輪郭の色で 1 ドット大きく描いてから、上に本当の色を塗る。
# 輪郭があると、ドット絵らしく、くっきりした見た目になる。

def circ_with_outline(x, y, r, col):
    pyxel.circ(x, y, r + 1, OUTLINE)
    pyxel.circ(x, y, r, col)


def elli_with_outline(x, y, w, h, col):
    pyxel.elli(x - 1, y - 1, w + 2, h + 2, OUTLINE)
    pyxel.elli(x, y, w, h, col)


def tri_with_outline(x1, y1, x2, y2, x3, y3, col):
    # 三角は大きくしにくいので、上下左右に 1 ドットずつずらして輪郭を描く
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        pyxel.tri(x1 + dx, y1 + dy, x2 + dx, y2 + dy, x3 + dx, y3 + dy, OUTLINE)
    pyxel.tri(x1, y1, x2, y2, x3, y3, col)


# ============================================================
# 4. 画面に出てくるもの
# ============================================================

# ------------------------------------------------------------
# 果物: なっている → 落ちている → なくなる → また、なる
# ------------------------------------------------------------

class Fruit:
    FALL_TIME = 30  # 口に届くまでのフレーム数（0.5 秒）

    def __init__(self, spot_x, spot_y, name):
        self.spot_x = spot_x  # 木になっている場所
        self.spot_y = spot_y
        self.grow(name)

    def grow(self, name):
        """新しい果物を、小さい状態から生やす。"""
        self.name = name
        self.x = self.spot_x
        self.y = self.spot_y
        self.state = "なっている"  # なっている / おちている / なくなった
        self.size = 0.0  # 0 から FRUIT_SCALE まで、少しずつ大きくなる
        self.shake_time = 0  # ぷるんと揺れる残り時間
        self.timer = 0  # 落ちている時間、または次がなるまでの時間

    def can_pick(self, x, y):
        """(x, y) を押したら、この果物を取れるか。"""
        if self.state != "なっている":
            return False
        return math.hypot(x - self.x, y - self.y) <= FRUIT_TOUCH_RANGE

    def fall(self):
        """動物の口に向かって落ち始める。"""
        self.state = "おちている"
        self.start_x = self.x
        self.start_y = self.y
        self.timer = 0
        play_sound(self.name)

    def shake(self):
        """食べてもらえないときは、ぷるんと揺れるだけ。"""
        self.shake_time = 20
        play_sound("ぷるん")

    def is_ready_to_grow(self):
        """なくなってから時間がたって、次の果物を生やしてよいか。"""
        return self.state == "なくなった" and self.timer <= 0

    def update(self, mouth_x, mouth_y):
        """毎フレームの動き。動物の口に届いたら True を返す。"""
        if self.state == "なっている":
            self.size = min(FRUIT_SCALE, self.size + 0.08)
            self.shake_time = max(0, self.shake_time - 1)

        elif self.state == "おちている":
            self.timer += 1
            t = self.timer / self.FALL_TIME  # 0（落ち始め）から 1（口に届く）まで増える
            # 横はまっすぐ、縦は t*t にすると、だんだん速く落ちて見える
            self.x = self.start_x + (mouth_x - self.start_x) * t
            self.y = self.start_y + (mouth_y - self.start_y) * t * t
            if t >= 1:
                self.state = "なくなった"
                self.timer = REGROW_TIME
                return True

        elif self.state == "なくなった":
            self.timer -= 1  # 0 になったら、Game が次の果物を生やす

        return False

    def draw(self, is_wanted=False):
        """is_wanted が True なら、動物が食べたい果物なので、ぴょこぴょこ動かして目立たせる。"""
        if self.state == "なくなった":
            return
        if self.state == "なっている":
            pyxel.line(self.spot_x, 16, self.spot_x, self.spot_y - 6, BROWN)  # 木とつながる茎
        wobble = math.sin(self.shake_time * 0.8) * 2  # 揺れているときは左右にずらす
        hop = 0
        if is_wanted and self.state == "なっている":
            hop = abs(math.sin(pyxel.frame_count * 0.1)) * 3
        rotate = self.timer * 12 if self.state == "おちている" else 0  # 落ちるときはくるくる回す
        draw_fruit(self.name, self.x + wobble, self.y - hop, self.size, rotate)


# ------------------------------------------------------------
# 動物: 気分（mood）によって、動きと顔が変わる
# ------------------------------------------------------------
#   あるいてくる → まつ（ふきだしで果物をおねだり）→ あける（果物を待つ）→ もぐもぐ → にっこり → まつ …
#   ちがう果物を押されたら → いやいや（首をふる）→ まつ
#   FULL_COUNT こ食べたら → おどる → かえる（右へ歩いていく）
#   押されたら → にっこり または びっくり

class Animal:
    def __init__(self, kind, x=-30):
        self.kind = ANIMALS[kind]  # 色や耳の形などの情報
        self.x = x  # 最初は画面の左の外にいて、歩いてくる
        self.y = 84  # 顔の真ん中の高さ
        self.jump_height = 0.0
        self.jump_speed = 0.0
        self.eaten = []  # 食べた果物の名前（お皿に表示する）
        self.wanted = None  # 食べたい果物の名前（ふきだしに出す）。None なら、まだ決めていない
        self.mood = "あるいてくる"
        self.mood_timer = 0  # 今の気分が終わるまでの残り時間。0 なら終わりなし
        self.blink_time = 0  # まばたきの残り時間
        self.look_x = 0  # 目がどっちを見ているか（-1〜1）
        self.look_y = 0

    # ---- 状態を調べる ----

    def mouth(self):
        """口の場所。果物はここに向かって落ちる。"""
        return self.x, self.y + 7 - self.jump_height

    def is_full(self):
        return len(self.eaten) >= FULL_COUNT

    def is_busy(self):
        """踊ったり歩いたりしているときは、果物を食べない。"""
        return self.mood in ("おどる", "あるいてくる", "かえる")

    def has_left(self):
        """右へ帰って、画面から見えなくなったか。"""
        return self.mood == "かえる" and self.x > WIDTH + 30

    def is_touched(self, x, y):
        return math.hypot(x - self.x, y - (self.y - self.jump_height)) <= 18

    def can_eat(self):
        """果物を受け取れるか。おねだり中で、口がふさがっていないとき。"""
        if self.wanted is None or self.is_busy():
            return False
        return self.mood not in ("あける", "もぐもぐ")

    def wants(self, fruit_name):
        return fruit_name == self.wanted

    # ---- 動作 ----

    def set_mood(self, mood, time=0):
        self.mood = mood
        self.mood_timer = time

    def jump(self, power=2.5):
        if self.jump_height == 0:
            self.jump_speed = power

    def look_at(self, x, y):
        """目を (x, y) の方に向ける。小さい子は「こっちを見た！」がうれしい。"""
        dx = x - self.x
        dy = y - self.y
        distance = max(1, math.hypot(dx, dy))
        self.look_x = dx / distance
        self.look_y = dy / distance

    def ask_for(self, fruit_name):
        """食べたい果物を決めて、ふきだしで見せる。"""
        self.wanted = fruit_name

    def wait_for_fruit(self):
        """果物が落ちてくるのを、口をあけて待つ。"""
        self.set_mood("あける")

    def eat(self, fruit_name):
        self.eaten.append(fruit_name)
        self.wanted = None  # 食べ終わったら、次に食べたいものを決め直す
        self.set_mood("もぐもぐ", 50)
        play_sound("もぐもぐ")

    def say_no(self):
        """ちがう果物を押されたとき。首をふるだけで、怒らない。"""
        self.set_mood("いやいや", 40)
        play_sound("いやいや")

    def smile(self):
        self.set_mood("にっこり", 40)
        self.jump()
        play_sound("わらう")

    def be_surprised(self):
        self.set_mood("びっくり", 30)
        self.jump(1.5)
        play_sound("びっくり")

    def react_to_touch(self):
        """押されたときの反応。毎回少し違うと、何度も押したくなる。"""
        if random.random() < 0.6:
            self.smile()
        else:
            self.be_surprised()

    def dance(self, time):
        self.set_mood("おどる", time)

    # ---- 毎フレームの動き ----

    def update(self):
        # ジャンプ（上に飛んで、重力で戻る）
        if self.jump_height > 0 or self.jump_speed > 0:
            self.jump_height += self.jump_speed
            self.jump_speed -= 0.25
            if self.jump_height <= 0:
                self.jump_height = 0
                self.jump_speed = 0

        # まばたき（ときどき目を閉じると、生きている感じが出る）
        if self.blink_time > 0:
            self.blink_time -= 1
        elif random.random() < 0.01:
            self.blink_time = 6

        # 気分の残り時間を減らし、0 になったら次の気分へ
        if self.mood_timer > 0:
            self.mood_timer -= 1
            if self.mood_timer == 0:
                self.on_mood_end()

        if self.mood == "あるいてくる":
            self.x += 1
            if self.x >= WIDTH / 2:
                self.x = WIDTH / 2
                self.smile()
        elif self.mood == "おどる":
            if self.mood_timer % 25 == 0:
                self.jump(3)
        elif self.mood == "かえる":
            self.x += 1.5

    def on_mood_end(self):
        """気分の時間が終わったとき、次に何をするか。"""
        if self.mood == "もぐもぐ":
            if self.is_full():
                self.dance(200)
                play_sound("おなかいっぱい")
            else:
                self.smile()
        elif self.mood == "おどる":
            self.set_mood("かえる")
        else:
            self.set_mood("まつ")

    # ---- 絵 ----

    def draw(self):
        x = self.x
        y = self.y - self.jump_height
        if self.mood == "おどる":
            x += math.sin(pyxel.frame_count * 0.3) * 4  # 踊るときは左右にゆらゆら
        elif self.mood == "いやいや":
            x += math.sin(pyxel.frame_count * 0.6) * 3  # 首をふるように、左右にすばやく
        self.draw_body(x, y)
        self.draw_ears(x, y)
        self.draw_face(x, y)

    def draw_body(self, x, y):
        col = self.kind["color"]
        belly = 24 + len(self.eaten) * 2  # 食べるほど、おなかが大きくなる
        walking = self.mood in ("あるいてくる", "かえる")
        step = 1 if walking and pyxel.frame_count % 16 < 8 else 0  # 足を交互に上げる
        happy = self.mood in ("にっこり", "おどる")
        arm_y = y + 4 if happy else y + 13  # うれしいときは手を上げる

        elli_with_outline(x - 12, y + 25 - step, 9, 6, col)  # 左足
        elli_with_outline(x + 3, y + 24 + step, 9, 6, col)  # 右足
        if self.kind["tail"]:
            # しっぽ: 小さな丸を斜めに並べて、ゆらゆら動かす
            sway = math.sin(pyxel.frame_count * 0.1) * 2
            for i in range(5):
                circ_with_outline(x + belly / 2 + 1 + i * 2, y + 22 - i * 3 + sway * i / 4, 2, col)
        elli_with_outline(x - belly / 2, y + 9, belly, 20, col)  # からだ
        pyxel.elli(x - belly / 4, y + 13, belly / 2, 13, self.kind["inner"])  # おなか
        elli_with_outline(x - belly / 2 - 4, arm_y, 7, 10, col)  # 左手
        elli_with_outline(x + belly / 2 - 3, arm_y, 7, 10, col)  # 右手

    def draw_ears(self, x, y):
        col = self.kind["color"]
        inner = self.kind["inner"]
        if self.kind["ears"] == "まる":
            for ex in (x - 12, x + 12):
                circ_with_outline(ex, y - 11, 5, col)
                pyxel.circ(ex, y - 11, 2, inner)
        elif self.kind["ears"] == "ながい":
            for ex in (x - 11, x + 3):
                elli_with_outline(ex, y - 33, 8, 24, col)
                pyxel.elli(ex + 2, y - 30, 4, 17, inner)
        elif self.kind["ears"] == "とがった":
            for side in (-1, 1):  # -1 = 左、1 = 右
                tri_with_outline(x + side * 14, y - 5, x + side * 12, y - 22, x + side * 2, y - 13, col)
                pyxel.tri(x + side * 12, y - 9, x + side * 11, y - 18, x + side * 5, y - 13, inner)

    def draw_face(self, x, y):
        circ_with_outline(x, y, 15, self.kind["color"])  # 頭
        if self.kind["stripes"] is not None:
            for dx in (-4, 0, 4):
                pyxel.line(x + dx, y - 14, x + dx, y - 10, self.kind["stripes"])  # しま模様
        pyxel.elli(x - 7, y + 1, 14, 11, self.kind["inner"])  # 口のまわり
        pyxel.circ(x - 10, y + 3, 2, PINK)  # ほっぺ
        pyxel.circ(x + 10, y + 3, 2, PINK)
        if self.kind["whiskers"]:
            for dy in (-1, 2):
                pyxel.line(x - 16, y + 3 + dy, x - 10, y + 4, NAVY)
                pyxel.line(x + 10, y + 4, x + 16, y + 3 + dy, NAVY)
        self.draw_eyes(x, y)
        pyxel.elli(x - 2, y + 2, 5, 3, self.kind["nose"])  # 鼻
        self.draw_mouth(x, y)

    def draw_eyes(self, x, y):
        ey = y - 4
        for ex in (x - 6, x + 6):
            if self.mood in ("にっこり", "おどる"):
                # にっこり目（へ の字を逆さにした形）
                pyxel.line(ex - 2, ey + 1, ex, ey - 1, NAVY)
                pyxel.line(ex, ey - 1, ex + 2, ey + 1, NAVY)
            elif self.mood == "びっくり":
                pyxel.circ(ex, ey, 3, WHITE)
                pyxel.circb(ex, ey, 3, NAVY)
                pyxel.pset(ex, ey, NAVY)
            elif self.blink_time > 0 or self.mood == "いやいや":
                pyxel.line(ex - 2, ey, ex + 2, ey, NAVY)  # 目を閉じている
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
            # 丸い口の上半分を、口のまわりの色でかくすと、笑った口になる
            pyxel.circ(x, my, 3, RED)
            pyxel.rect(x - 3, my - 3, 7, 3, self.kind["inner"])
        elif self.mood == "びっくり":
            pyxel.circb(x, my + 1, 2, NAVY)
        elif self.mood == "いやいや":
            # への字の口
            pyxel.line(x - 3, my + 1, x, my - 1, NAVY)
            pyxel.line(x, my - 1, x + 3, my + 1, NAVY)
        else:
            # ω の形の口
            pyxel.line(x - 3, my, x - 1, my + 1, NAVY)
            pyxel.line(x - 1, my + 1, x, my, NAVY)
            pyxel.line(x, my, x + 1, my + 1, NAVY)
            pyxel.line(x + 1, my + 1, x + 3, my, NAVY)

    def draw_bubble(self):
        """顔の右に、ふきだしで食べたい果物を出す。
        文字が読めなくても、絵を見れば「これがほしいんだな」と分かる。"""
        if not self.can_eat():
            return
        head_y = self.y - self.jump_height
        bx = self.x + 40  # ふきだしの真ん中
        by = head_y - 8
        if self.mood == "いやいや":
            by -= abs(math.sin(pyxel.frame_count * 0.4)) * 4  # 「これだよ！」とはねる
        # しっぽ（顔の方を向いた三角）→ 丸 → もう一度しっぽの白（丸とつなげる）→ 果物 の順に描く
        tail = (bx - 13, by - 2, bx - 13, by + 6, self.x + 16, head_y + 2)
        tri_with_outline(*tail, WHITE)
        elli_with_outline(bx - 16, by - 15, 32, 30, WHITE)
        pyxel.tri(*tail, WHITE)
        draw_fruit(self.wanted, bx, by, 1.5)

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
# 花・キラキラ・小鳥
# ------------------------------------------------------------

class Spark:
    """キラキラや花火の粒。ランダムな向きに飛んで、少しずつ落ちて消える。"""

    def __init__(self, x, y, col, speed=2.0, gravity=0.08):
        angle = random.uniform(0, math.pi * 2)
        power = random.uniform(0.5, speed)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * power  # 横に動く速さ
        self.vy = math.sin(angle) * power  # 縦に動く速さ
        self.gravity = gravity
        self.col = col
        self.life = random.randint(20, 40)  # 消えるまでのフレーム数

    def is_alive(self):
        return self.life > 0

    def update(self):
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self):
        if self.life > 10:
            pyxel.circ(self.x, self.y, 1, self.col)
        else:
            pyxel.pset(self.x, self.y, self.col)  # 消える前は小さくする


class Flower:
    """地面を押すと咲く花。小さいところから開く。"""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.col = random.choice([RED, PINK, YELLOW, WHITE, PURPLE])
        self.size = 0.0

    def update(self):
        self.size = min(3, self.size + 0.2)

    def draw(self):
        top = self.y - self.size * 2
        pyxel.line(self.x, self.y, self.x, top, GREEN)  # くき
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):  # 花びら 4 まい
            pyxel.circ(self.x + dx * self.size, top + dy * self.size, self.size * 0.7, self.col)
        pyxel.circ(self.x, top, self.size * 0.5, YELLOW)  # まんなか


class Bird:
    """ときどき草むらから顔を出す小鳥（いないいないばあ）。
    かくれている → のぞいている →（押されたら）とんでいく / （押されなければ）またかくれる"""

    BUSH_X = 140  # 草むらの場所
    PEEK_TIME = 240  # 顔を出している時間（4 秒）

    def __init__(self):
        self.hide()

    def hide(self):
        self.state = "かくれている"
        self.timer = random.randint(5 * FPS, 10 * FPS)  # 次に顔を出すまで（5〜10 秒）
        self.x = self.BUSH_X
        self.y = GROUND_Y + 2
        self.peek = 0.0  # どれだけ顔を出しているか（0〜10）

    def is_touched(self, x, y):
        return self.state == "のぞいている" and math.hypot(x - self.x, y - (self.y - self.peek)) <= 12

    def fly_away(self):
        self.state = "とんでいる"
        play_sound("ことり")

    def update(self):
        if self.state == "かくれている":
            self.peek = max(0, self.peek - 0.5)
            self.timer -= 1
            if self.timer <= 0:
                self.state = "のぞいている"
                self.timer = self.PEEK_TIME
        elif self.state == "のぞいている":
            self.peek = min(10, self.peek + 0.5)
            self.timer -= 1
            if self.timer <= 0:
                self.hide()
        elif self.state == "とんでいる":
            self.x -= 1.5
            self.y -= 1.2
            if self.y < -10:
                self.hide()

    def draw(self):
        if self.state == "かくれている" and self.peek == 0:
            return
        x = self.x
        y = self.y - self.peek
        pyxel.circ(x, y, 5, YELLOW)  # からだ
        pyxel.tri(x - 6, y, x - 9, y - 2, x - 9, y + 2, ORANGE)  # くちばし
        pyxel.pset(x - 2, y - 2, BLACK)  # 目
        if self.state == "とんでいる":
            wing = -4 if pyxel.frame_count % 8 < 4 else 2  # 羽を上下させる
            pyxel.tri(x, y, x + 6, y + wing, x + 2, y + 1, ORANGE)


# ============================================================
# 5. ゲーム全体
# ============================================================
# 場面（scene）は 3 つ:
#   スタート … 大きなりんご。どこかを押すと始まる
#   あそぶ   … 動物に果物を食べさせる
#   ゴール   … 全部の動物がおなかいっぱいになったら、みんなで踊る → スタートへ

class Game:
    def __init__(self):
        pyxel.init(WIDTH, HEIGHT, title="どうぶつに たべさせよう", fps=FPS)
        pyxel.mouse(True)  # マウスの矢印を見せる（タッチでも同じように動く）
        load_pictures()
        make_sounds()
        self.reset()
        pyxel.run(self.update, self.draw)  # ここから、update と draw が 1 秒に 60 回呼ばれる

    def reset(self):
        """最初の状態にもどす（ゴールのあと、もう一度遊ぶときにも使う）。"""
        self.scene = "スタート"
        # 木には、ちがう種類の果物を並べる（同じものがあると、どれを押すか迷うため）
        names = random.sample(FRUIT_NAMES, len(FRUIT_SPOTS))
        self.fruits = []
        for (x, y), name in zip(FRUIT_SPOTS, names):
            self.fruits.append(Fruit(x, y, name))
        self.animal_number = 0  # 今いる動物は、ANIMALS の何番目か
        self.animal = Animal(self.animal_number)
        self.party = []  # ゴールで踊る動物たち
        self.goal_timer = 0
        self.bird = Bird()
        self.flowers = []
        self.sparks = []
        self.idle_time = 0  # 何も押さずにいる時間

    # ---- タップされたとき ----

    def on_tap(self, x, y):
        """押された場所によって、何が起きるかを決める。
        上から順に調べて、最初に当てはまったものだけが反応する。"""
        self.idle_time = 0

        if self.bird.is_touched(x, y):
            self.bird.fly_away()
            self.add_sparks(x, y, YELLOW, 8)
            return

        for fruit in self.fruits:
            if fruit.can_pick(x, y):
                if not self.animal.can_eat():
                    fruit.shake()  # 動物がまだ準備できていない
                elif self.animal.wants(fruit.name):
                    fruit.fall()  # 正解！ 口に向かって落ちる
                    self.animal.wait_for_fruit()
                else:
                    fruit.shake()  # ちがう果物。動物が首をふって教える
                    self.animal.say_no()
                return

        if self.animal.is_touched(x, y):
            self.animal.react_to_touch()
            return

        self.tap_background(x, y)

    def tap_background(self, x, y):
        """何もないところを押したとき。地面なら花、空ならキラキラ。"""
        if y >= GROUND_Y:
            self.flowers.append(Flower(x, y + 4))
            if len(self.flowers) > 15:
                self.flowers.pop(0)  # 多くなりすぎたら、古い花から消す
        else:
            self.add_sparks(x, y, random.choice([WHITE, YELLOW, PINK]), 10)
        play_sound("きらきら")

    def add_sparks(self, x, y, col, count, speed=2.0, gravity=0.08):
        for _ in range(count):
            self.sparks.append(Spark(x, y, col, speed, gravity))

    def add_fireworks(self):
        x = random.randint(20, WIDTH - 20)
        y = random.randint(45, 70)
        col = random.choice([RED, YELLOW, PINK, WHITE, LIME])
        self.add_sparks(x, y, col, 24, speed=2.5, gravity=0.03)
        play_sound("はなび")

    # ---- 毎フレームの動き ----

    def update(self):
        tapped = pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT)  # 画面のタッチも、これで分かる
        x = pyxel.mouse_x
        y = pyxel.mouse_y

        if self.scene == "スタート":
            # ブラウザは、一度画面を押すまで音を鳴らせない。だから最初にこの画面を挟む
            if tapped:
                self.scene = "あそぶ"
                play_sound("わらう")
                self.add_sparks(WIDTH / 2, HEIGHT / 2, RED, 20)
        elif self.scene == "あそぶ":
            self.update_play(tapped, x, y)
        elif self.scene == "ゴール":
            self.update_goal(tapped, x, y)

        for spark in self.sparks:
            spark.update()
        self.sparks = [spark for spark in self.sparks if spark.is_alive()]

    def update_play(self, tapped, x, y):
        self.idle_time += 1
        if tapped:
            self.on_tap(x, y)

        # 果物を動かす。口に届いたら、動物が食べる
        mouth_x, mouth_y = self.animal.mouth()
        falling_fruit = None
        for fruit in self.fruits:
            reached_mouth = fruit.update(mouth_x, mouth_y)
            if reached_mouth:
                self.animal.eat(fruit.name)
                self.add_sparks(mouth_x, mouth_y, WHITE, 6, speed=1.5)
            if fruit.state == "おちている":
                falling_fruit = fruit
            if fruit.is_ready_to_grow():
                fruit.grow(self.choose_new_fruit_name())

        # 食べたいものがまだ決まっていなければ、木になっている果物から 1 つ選ぶ
        if self.animal.mood == "まつ" and self.animal.wanted is None:
            ready_names = [fruit.name for fruit in self.fruits if fruit.state == "なっている"]
            if ready_names:
                self.animal.ask_for(random.choice(ready_names))

        # 動物の目は、落ちてくる果物か、押した場所を見る
        if falling_fruit is not None:
            self.animal.look_at(falling_fruit.x, falling_fruit.y)
        elif tapped:
            self.animal.look_at(x, y)

        self.animal.update()

        # おなかいっぱいで踊っている間は、花火を上げる
        if self.animal.mood == "おどる" and self.animal.mood_timer % 30 == 0:
            self.add_fireworks()

        # 動物が帰ったら、次の動物を呼ぶ。全員食べ終わったらゴール
        if self.animal.has_left():
            self.animal_number += 1
            if self.animal_number < len(ANIMALS):
                self.animal = Animal(self.animal_number)
            else:
                self.start_goal()

        self.bird.update()
        for flower in self.flowers:
            flower.update()

    def choose_new_fruit_name(self):
        """木にまだない果物から、次に生やすものを選ぶ。"""
        on_tree = [fruit.name for fruit in self.fruits if fruit.state != "なくなった"]
        choices = [name for name in FRUIT_NAMES if name not in on_tree]
        return random.choice(choices)

    def start_goal(self):
        """ゴール: 全部の動物が横に並んで踊る。"""
        self.scene = "ゴール"
        self.goal_timer = GOAL_TIME
        self.party = []
        count = len(ANIMALS)
        for i in range(count):
            animal = Animal(i, x=WIDTH * (i + 1) / (count + 1))  # 横に等間隔で並べる
            animal.eaten = [random.choice(FRUIT_NAMES) for _ in range(FULL_COUNT)]  # みんなおなかいっぱい
            animal.dance(GOAL_TIME)
            self.party.append(animal)
        play_sound("おなかいっぱい")

    def update_goal(self, tapped, x, y):
        if tapped:
            self.tap_background(x, y)
        for animal in self.party:
            animal.update()
        self.goal_timer -= 1
        if self.goal_timer % 15 == 0:
            self.add_fireworks()
        if self.goal_timer <= 0:
            self.reset()  # スタート画面にもどって、もう一度遊べる

    # ---- 毎フレームの描画 ----

    def draw(self):
        # 後から描いたものが手前に見える。奥のもの（背景）から順に描く
        self.draw_background()

        if self.scene == "スタート":
            bounce = abs(math.sin(pyxel.frame_count * 0.08)) * 10  # ぽよんぽよんとはねる
            draw_fruit("りんご", WIDTH / 2, HEIGHT / 2 - bounce, 4)
            draw_hand(WIDTH / 2 + 8, HEIGHT / 2 + 20)

        elif self.scene == "あそぶ":
            for flower in self.flowers:
                flower.draw()
            self.bird.draw()
            self.draw_bush()  # 小鳥より後に描くと、小鳥が草むらのうしろにかくれる
            self.animal.draw()
            self.animal.draw_bubble()
            self.animal.draw_plates()
            for fruit in self.fruits:
                fruit.draw(is_wanted=self.animal.can_eat() and self.animal.wants(fruit.name))
            if self.should_show_hint():
                self.draw_hint()

        elif self.scene == "ゴール":
            for flower in self.flowers:
                flower.draw()
            self.draw_bush()
            for animal in self.party:
                animal.draw()

        for spark in self.sparks:
            spark.draw()

    def should_show_hint(self):
        """指でヒントを出すか。出すのは次のとき:
        最初の 1 こを食べるまで / ちがう果物を押したとき / しばらく何も押さないとき"""
        if not self.animal.can_eat():
            return False
        first_time = self.animal_number == 0 and len(self.animal.eaten) == 0
        wrong_fruit = self.animal.mood == "いやいや"
        return first_time or wrong_fruit or self.idle_time > HINT_TIME

    def draw_hint(self):
        """動物が食べたい果物を、指でトントンと指す。"""
        for fruit in self.fruits:
            if fruit.state == "なっている" and self.animal.wants(fruit.name):
                draw_hand(fruit.x, fruit.y + 10)

    def draw_background(self):
        pyxel.cls(SKY)  # 空
        pyxel.rect(0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y, LIME)  # 地面
        pyxel.rect(8, 20, 8, GROUND_Y - 20, BROWN)  # 木の幹
        for cx, cy, r in ((10, -2, 22), (45, -6, 24), (80, -8, 24), (115, -6, 24), (150, -2, 22)):
            pyxel.circ(cx, cy, r, GREEN)  # もこもこの葉っぱ

    def draw_bush(self):
        for dx, r in ((-8, 7), (0, 9), (8, 7)):
            pyxel.circ(Bird.BUSH_X + dx, GROUND_Y + 4, r, GREEN)


# ゲームを始める
Game()
