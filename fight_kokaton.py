
import os
import random
import sys
import time
import math
import pygame as pg


# ==========================================
# ゲームの基本設定
# ==========================================

WIDTH = 1100
HEIGHT = 650

# 現在のPythonファイルがあるフォルダを取得
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# figフォルダがなければ一つ上のフォルダを確認
if not os.path.isdir(os.path.join(BASE_DIR, "fig")):
    BASE_DIR = os.path.dirname(BASE_DIR)

# 作業フォルダを変更
os.chdir(BASE_DIR)


# ==========================================
# 共通関数
# ==========================================

def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内にあるかどうかを判定する

    引数：obj_rct（オブジェクトのRect）
    戻り値：横方向と縦方向の画面内判定
    """

    yoko, tate = True, True

    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False

    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False

    return yoko, tate


# ==========================================
# Birdクラス
# ==========================================

class Bird:
    """
    こうかとんを管理するクラス
    """

    # キーと移動量の対応
    delta = {
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }

    # こうかとんの画像を読み込む
    img0 = pg.transform.rotozoom(
        pg.image.load("fig/3.png"), 0, 0.9
    )

    img = pg.transform.flip(img0, True, False)

    # 移動方向に応じた画像
    imgs = {
        (+5, 0): img,
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),
        (-5, 0): img0,
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),
    }

    def __init__(self, xy: tuple[int, int]):
        """
        こうかとんの初期設定
        """

        # 初期画像を右向きに設定
        self.img = __class__.imgs[(+5, 0)]

        # 画像のRectを取得
        self.rct = self.img.get_rect()

        # 初期位置を設定
        self.rct.center = xy

        # こうかとんの向きを設定（デフォルトは右向き）
        self.dire = (+5, 0)

    def change_img(self, num: int, screen: pg.Surface):
        """
        こうかとんの画像を変更する
        """

        self.img = pg.transform.rotozoom(
            pg.image.load(f"fig/{num}.png"), 0, 0.9
        )

        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        キー入力に応じてこうかとんを移動させる
        """

        # 移動量の合計を初期化
        sum_mv = [0, 0]

        # 押されたキーの移動量を加算
        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]

        # こうかとんを移動
        self.rct.move_ip(sum_mv)

        # 画面外に出た場合は移動を取り消す
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])

        # 移動している場合は向きを更新
        if sum_mv != [0, 0]:
            self.dire = tuple(sum_mv)
            self.img = __class__.imgs[self.dire]

        # こうかとんを画面に描画
        screen.blit(self.img, self.rct)


# ==========================================
# Beamクラス
# 演習問題4：向きに応じたビーム
# ==========================================

class Beam:
    """
    こうかとんが放つビームを管理するクラス
    """

    def __init__(self, bird: Bird, giant=False):
        """
        ビームの初期設定

        bird：ビームを放つこうかとん
        giant：巨大化スキルが有効かどうか
        """
# 演習問題5：巨大化スキルに対応したBeamクラス
        # ビーム画像を読み込む
        img = pg.image.load("fig/beam.png")

        # こうかとんの向きを取得
        self.vx, self.vy = bird.dire

        # 直交座標から極座標の角度に変換
        rad = math.atan2(-self.vy, self.vx)

        # 弧度法から度数法に変換
        angle = math.degrees(rad)

        # ビームを向きに合わせて回転
        img = pg.transform.rotozoom(img, angle, 1)

        # 巨大化スキルが有効なら5倍に拡大
        scale = 5 if giant else 1
        self.img = pg.transform.rotozoom(img, 0, scale)

        # ビームのRectを取得
        self.rct = self.img.get_rect()

        # こうかとんの大きさと向きを考慮して初期位置を設定
        self.rct.centerx = (
            bird.rct.centerx + bird.rct.width * self.vx / 5
        )

        self.rct.centery = (
            bird.rct.centery + bird.rct.height * self.vy / 5
        )

    def update(self, screen: pg.Surface):
        """
        ビームを移動させて画面に描画する
        """

        # ビームを移動
        self.rct.move_ip(self.vx, self.vy)

        # 画面内にある場合だけ描画
        if check_bound(self.rct) == (True, True):
            screen.blit(self.img, self.rct)


# ==========================================
# Scoreクラス
# 練習問題1：スコア表示
# ==========================================

class Score:
    """
    スコアを表示するクラス
    """

    def __init__(self):

        # フォントの設定
        self.fonto = pg.font.Font(None, 50)

        # 文字色を青に設定
        self.color = (0, 0, 255)

        # スコアの初期値を0に設定
        self.score = 0

        # 最初に表示する文字列Surfaceを生成
        self.img = self.fonto.render(
            "Score: 0", 0, self.color
        )

        # 文字列のRectを取得
        self.rct = self.img.get_rect()

        # 画面左下から50ピクセルの位置に設定
        self.rct.center = (100, HEIGHT - 50)

    def update(self, screen: pg.Surface):
        """
        現在のスコアを画面に表示する
        """

        # 現在のスコアを文字列Surfaceに変換
        self.img = self.fonto.render(
            f"Score: {self.score}", 0, self.color
        )

        # 画面に描画
        screen.blit(self.img, self.rct)


# ==========================================
# Bombクラス
# ==========================================

class Bomb:
    """
    爆弾を管理するクラス
    """

    def __init__(self, color: tuple[int, int, int], rad: int):

        # 爆弾画像を生成
        self.img = pg.Surface((2 * rad, 2 * rad))

        # 円を描画
        pg.draw.circle(self.img, color, (rad, rad), rad)

        # 黒色を透明にする
        self.img.set_colorkey((0, 0, 0))

        # Rectを取得
        self.rct = self.img.get_rect()

        # 爆弾の初期位置をランダムに設定
        self.rct.center = (
            random.randint(rad, WIDTH - rad),
            random.randint(rad, HEIGHT - rad)
        )

        # 爆弾の移動速度
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        """
        爆弾を移動させて画面に描画する
        """

        # 画面端に到達したか判定
        yoko, tate = check_bound(self.rct)

        # 横方向の画面端で反転
        if not yoko:
            self.vx *= -1

        # 縦方向の画面端で反転
        if not tate:
            self.vy *= -1

        # 爆弾を移動
        self.rct.move_ip(self.vx, self.vy)

        # 爆弾を描画
        screen.blit(self.img, self.rct)


# ==========================================
# Explosionクラス
# 演習問題3：爆発エフェクト
# ==========================================

class Explosion:
    """
    爆発エフェクトを管理するクラス
    """

    def __init__(self, bomb: Bomb):

        # 爆発画像を読み込む
        img = pg.image.load("fig/explosion.gif")

        # 爆発画像と反転画像をリストに格納
        self.imgs = [
            img,
            pg.transform.flip(img, True, True)
        ]

        # 爆発画像のRectを取得
        self.rct = self.imgs[0].get_rect()

        # 爆弾があった位置に設定
        self.rct.center = bomb.rct.center

        # 爆発の残り時間
        self.life = 15

        # 画像切り替え用のカウンタ
        self.counter = 0

    def update(self, screen: pg.Surface):
        """
        爆発エフェクトを画面に描画する
        """

        # 爆発の残り時間を1減らす
        self.life -= 1

        # 画像切り替え用カウンタを増やす
        self.counter += 1

        # 爆発の残り時間がある場合だけ描画
        if self.life > 0:

            # 3フレームごとに画像を切り替える
            index = (self.counter // 3) % 2

            # 爆発画像を描画
            screen.blit(self.imgs[index], self.rct)


# ==========================================
# main関数
# ==========================================

def main():

    # ウィンドウのタイトルを設定
    pg.display.set_caption("たたかえ！こうかとん")

    # ゲーム画面を生成
    screen = pg.display.set_mode((WIDTH, HEIGHT))

    # 背景画像を読み込む
    bg_img = pg.image.load("fig/pg_bg.jpg")

    # こうかとんのインスタンスを生成
    bird = Bird((300, 200))

    # 爆弾のインスタンスを生成
    bomb = Bomb((255, 0, 0), 10)

    # スコアのインスタンスを生成
    score = Score()

# 演習問題2：複数ビーム
# Beamインスタンスを複数管理するための空リストを生成する
# beams：Beamインスタンスを格納するリスト
    # 複数のビームを管理する空リスト
    beams = []

    # 爆発エフェクトを管理する空リスト
    explosions = []

# 演習問題5：巨大化スキルの設定
    # 巨大化スキルの設定
    GIANT_DURATION = 3
    GIANT_COOLDOWN = 3

    # スキルの終了時刻とクールタイム終了時刻
    giant_end_time = 0
    giant_cooldown_end = 0

    # スキル表示用フォント
    skill_font = pg.font.Font(None, 32)

    # 時間管理用Clock
    clock = pg.time.Clock()

    # ゲームループ
    while True:

        # 現在時刻を取得
        now = time.time()

        # イベント処理
        for event in pg.event.get():

            # 終了ボタンが押された場合
            if event.type == pg.QUIT:
                return
# 演習問題5：Eキーで巨大化スキルを発動する
            # Eキーで巨大化スキルを発動
            if event.type == pg.KEYDOWN and event.key == pg.K_e:

                # クールタイムが終了している場合
                if now >= giant_cooldown_end:

                    # スキル有効時間を設定
                    giant_end_time = now + GIANT_DURATION

                    # クールタイム終了時刻を設定
                    giant_cooldown_end = (
                        giant_end_time + GIANT_COOLDOWN
                    )

                    print("巨大化スキル発動！")

# 演習問題2：複数ビーム
# SPACEキーが押された場合
            # SPACEキーでビームを発射
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:

                # 巨大化スキルが有効か判定
                giant = now < giant_end_time

                # Beamインスタンスを生成してリストに追加
                beams.append(Beam(bird, giant))

        # 背景を描画
        screen.blit(bg_img, (0, 0))

        # スキルの残り時間を計算
        giant_remaining = max(0, giant_end_time - now)

        # スキルの状態を表示
        if giant_remaining > 0:

            skill_text = (
                f"Giant Beam: ACTIVE {giant_remaining:.1f}s"
            )

        elif now < giant_cooldown_end:

            skill_text = (
                f"Giant Beam: COOL "
                f"{giant_cooldown_end - now:.1f}s"
            )

        else:
            skill_text = "Giant Beam: READY"

        # スキル表示用Surfaceを生成
        skill_img = skill_font.render(
            skill_text, True, (255, 255, 0)
        )

        # スキル状態を画面に描画
        screen.blit(skill_img, (20, 20))

        # こうかとんと爆弾の衝突判定
        if bomb is not None:

            if bird.rct.colliderect(bomb.rct):

                # ゲームオーバー画像に変更
                bird.change_img(8, screen)

                # Game Overを表示
                fonto = pg.font.Font(None, 80)
                txt = fonto.render(
                    "Game Over", True, (255, 0, 0)
                )

                screen.blit(
                    txt,
                    (WIDTH // 2 - 150, HEIGHT // 2 - 150)
                )

                pg.display.update()
                time.sleep(1)
                return

        # ビームと爆弾の衝突判定
        if bomb is not None:

            # ビームを1つずつ確認
            for beam in beams:

                # ビームが爆弾に当たった場合
                if beam is not None and beam.rct.colliderect(bomb.rct):

                    # 爆発エフェクトを生成してリストに追加
                    explosions.append(Explosion(bomb))

                    # ビームを削除対象にする
                    beams[beams.index(beam)] = None

                    # スコアを1点加算
                    score.score += 1

                    # 新しい爆弾を生成
                    bomb = Bomb((255, 0, 0), 10)

                    # 1つの爆弾につき1回だけ命中判定
                    break

        # Noneではないビームだけを残す
        beams = [
            beam for beam in beams
            if beam is not None
        ]

        # キー入力状態を取得
        key_lst = pg.key.get_pressed()

        # こうかとんを移動・描画
        bird.update(key_lst, screen)

        # ビームを1つずつ移動・描画
        for beam in beams:

            beam.update(screen)

        # 画面外に出たビームをリストから削除
        beams = [
            beam for beam in beams
            if check_bound(beam.rct) == (True, True)
        ]

        # 爆弾を移動・描画
        if bomb is not None:
            bomb.update(screen)

        # 爆発エフェクトを更新・描画
        for explosion in explosions:
            explosion.update(screen)

        # lifeが0より大きい爆発だけを残す
        explosions = [
            explosion for explosion in explosions
            if explosion.life > 0
        ]

        # スコアを画面に描画
        score.update(screen)

        # 画面を更新
        pg.display.update()

        # フレームレートを50に設定
        clock.tick(50)


# ==========================================
# プログラムの実行開始
# ==========================================

if __name__ == "__main__":

    # Pygameを初期化
    pg.init()

    # main関数を実行
    main()

    # Pygameを終了
    pg.quit()

    # プログラムを終了
    sys.exit()
